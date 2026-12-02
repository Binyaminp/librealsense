## License: Apache 2.0. See LICENSE file in root directory.
## Copyright(c) 2026 RealSense, Inc. All Rights Reserved.

###############################################
##   Custom NN output drawn over Color       ##
###############################################

# Shows a custom network's output map (a segmentation mask, a heat map) over the Color frame it ran on.
# The tensor shapes and scales come from the model package (.hkrp) uploaded to slot 2, since the camera
# doesn't describe its tensors yet.
#
#   python custom_nn_overlay.py --package CustomNN.hkrp
#   python custom_nn_overlay.py --package CustomNN.hkrp --threshold 0.5 --record demo.mp4
#   python custom_nn_overlay.py --package CustomNN.hkrp --playback recording.db3
#
# Keys: q / Esc quits, t toggles mask / heat map, f toggles squash / crop framing (the camera squashes Color into the input).

import argparse
import json
import struct
import time

import cv2
import numpy as np
import pyrealsense2 as rs

DTYPES = { 's16': np.int16, 'u16': np.uint16, 's8': np.int8, 'u8': np.uint8, 'f32': np.float32 }


def package_metadata( path ):
    """The model description (entry 0x0100) of an HKR package: header <4sHHIHHII, then <HHIIIII per entry."""
    data = open( path, 'rb' ).read()
    magic, version, header_size, flags, count, kind, total, crc = struct.unpack_from( '<4sHHIHHII', data )
    for i in range( count ):
        entry, entry_flags, offset, size = struct.unpack_from( '<HHIIIII', data, 24 + 28 * i )[:4]
        if entry == 0x0100:
            return json.loads( data[offset:offset + size].rstrip( b'\0' ) )
    raise SystemExit( f'{path}: no model description (entry 0x0100) in the package' )


def output_map( tensor, desc, channel ):
    """The tensor as a float H x W map: dequantised, laid out by the description's sizes and strides."""
    dtype = np.dtype( DTYPES[desc['dtype']] )
    raw = np.frombuffer( bytes( tensor.data ), dtype=dtype )
    sizes, strides = desc['sizes'], desc['strides']
    values = np.lib.stride_tricks.as_strided( raw, shape=sizes, strides=[s * dtype.itemsize for s in strides] )
    values = values.astype( np.float32 ) / ( desc.get( 'dequant_scale' ) or 1.0 )
    if len( sizes ) == 2:
        return values
    channels_first = desc.get( 'format', 'NCHW' ) == 'NCHW'
    planes = values if channels_first else np.moveaxis( values, -1, 0 )
    return planes[channel] if channel >= 0 else planes.max( axis=0 )


def overlay( color, value_map, threshold, crop, heat ):
    """Draws the map over the part of the Color frame the network saw: the centre square, or all of it."""
    h, w = color.shape[:2]
    x0, y0, rw, rh = ( ( w - min( h, w ) ) // 2, ( h - min( h, w ) ) // 2, min( h, w ), min( h, w ) ) if crop else ( 0, 0, w, h )
    scaled = cv2.resize( value_map, ( rw, rh ), interpolation=cv2.INTER_LINEAR )
    region = color[y0:y0 + rh, x0:x0 + rw]
    if heat:
        low, high = float( scaled.min() ), float( scaled.max() )
        norm = np.uint8( 255 * ( scaled - low ) / ( high - low ) ) if high > low else np.zeros_like( scaled, np.uint8 )
        region[:] = cv2.addWeighted( region, 0.5, cv2.applyColorMap( norm, cv2.COLORMAP_JET ), 0.5, 0 )
    else:
        mask = scaled > threshold
        tint = region.copy()
        tint[mask] = ( 0, 200, 0 )
        region[:] = cv2.addWeighted( region, 0.55, tint, 0.45, 0 )
        contours, _ = cv2.findContours( mask.astype( np.uint8 ), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE )
        cv2.drawContours( region, contours, -1, ( 0, 255, 0 ), 2 )
    if crop and ( x0 or y0 ):
        cv2.rectangle( color, ( x0, y0 ), ( x0 + rw - 1, y0 + rh - 1 ), ( 255, 255, 255 ), 1 )


def main():
    parser = argparse.ArgumentParser( description='Draw a Custom NN output over the Color stream' )
    parser.add_argument( '--package', required=True, help='the .hkrp uploaded to slot 2 (for tensor shapes and scales)' )
    parser.add_argument( '--output', type=int, default=0, help='which output tensor to draw' )
    parser.add_argument( '--channel', type=int, default=0, help='channel of a multi-channel output; -1 for the max over channels' )
    parser.add_argument( '--threshold', type=float, default=0.5, help='mask threshold on the dequantised value' )
    parser.add_argument( '--color', default='640x480', help='Color resolution, WxH' )
    parser.add_argument( '--crop', action='store_true', help='draw over the centre square, for a camera that crops Color instead of squashing it' )
    parser.add_argument( '--heat', action='store_true', help='start in heat-map mode' )
    parser.add_argument( '--serial', help='camera serial number' )
    parser.add_argument( '--playback', help='play a recording instead of a camera' )
    parser.add_argument( '--record', help='also write the shown frames to this .mp4' )
    args = parser.parse_args()

    meta = package_metadata( args.package )
    desc = meta['outputs'][args.output]
    print( f"model id {meta.get( 'model_id', 0 )}, output {args.output} '{desc['name']}' {desc['dtype']} {desc['format']} {desc['sizes']}" )

    cfg = rs.config()
    if args.playback:
        cfg.enable_device_from_file( args.playback, repeat_playback=True )
    else:
        if args.serial:
            cfg.enable_device( args.serial )
        width, height = map( int, args.color.lower().split( 'x' ) )
        cfg.enable_stream( rs.stream.color, width, height, rs.format.bgr8, 30 )
    cfg.enable_stream( rs.stream.custom_nn )
    pipe = rs.pipeline()
    pipe.start( cfg )

    crop, heat = args.crop, args.heat
    writer, last_map, last_note, stamps = None, None, '', []
    try:
        while True:
            frames = pipe.wait_for_frames()
            color_frame = frames.get_color_frame()
            if not color_frame:
                continue
            color = np.asanyarray( color_frame.get_data() )
            if color_frame.get_profile().format() == rs.format.rgb8:
                color = cv2.cvtColor( color, cv2.COLOR_RGB2BGR )
            color = color.copy()

            nn = frames.get_custom_nn_frame()
            if nn:
                nn = nn.as_custom_nn_frame()
                if nn.status():
                    last_map, last_note = None, nn.status_message()
                else:
                    last_map = output_map( nn.tensor( args.output ), desc, args.channel )
                    last_note = f'model {nn.model_id()}  frame {nn.source_frame_id()}'
                    stamps = [ t for t in stamps if t > time.time() - 2 ] + [ time.time() ]
            if last_map is not None:
                overlay( color, last_map, args.threshold, crop, heat )

            rate = f'  {len( stamps ) / 2:.0f} NN fps' if stamps else ''
            cv2.putText( color, last_note + rate, ( 10, 25 ), cv2.FONT_HERSHEY_SIMPLEX, 0.6, ( 255, 255, 255 ), 2 )
            cv2.imshow( 'Custom NN', color )
            if args.record:
                if writer is None:
                    writer = cv2.VideoWriter( args.record, cv2.VideoWriter_fourcc( *'mp4v' ), 30, color.shape[1::-1] )
                writer.write( color )

            key = cv2.waitKey( 1 ) & 0xFF
            if key in ( ord( 'q' ), 27 ):
                break
            if key == ord( 't' ):
                heat = not heat
            if key == ord( 'f' ):
                crop = not crop
    finally:
        pipe.stop()
        if writer:
            writer.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
