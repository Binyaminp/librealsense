// License: Apache 2.0. See LICENSE file in root directory.
// Copyright(c) 2026 RealSense, Inc. All Rights Reserved.

import { useEffect, useRef, useState } from 'react'
import { apiClient } from '../api/client'
import { onEvent } from '../api/events'
import type { DeviceInfo, NnUploadSupport } from '../api/types'

// Overall progress: the SDK's upload fills [0, UPLOADED], the camera's restart the rest. The SDK reports above
// SDK_WRITING only while the camera writes flash, as the legacy viewer shows (common/nn-upload-model.cpp)
const UPLOADED = 0.95
const SDK_WRITING = 0.9

type Stage = 'setup' | 'loading' | 'restarting' | 'done' | 'failed'

/** The server's refusal (the SDK's own message), else the error's */
function errorText(err: unknown, fallback: string): string {
  const e = err as { response?: { data?: { detail?: string } }; message?: string } | undefined
  return e?.response?.data?.detail ?? e?.message ?? fallback
}

interface LoadWeightsModalProps {
  device: DeviceInfo
  streaming: boolean
  onClose: () => void
}

/** Pick an .hkrp package and load it into the camera's object detector, then follow it through the restart */
export function LoadWeightsModal({ device, streaming, onClose }: LoadWeightsModalProps) {
  const [support, setSupport] = useState<NnUploadSupport | null>(null)
  const [file, setFile] = useState<File | null>(null)
  const [stage, setStage] = useState<Stage>('setup')
  const [sdkProgress, setSdkProgress] = useState(0)
  const [error, setError] = useState('')
  const picker = useRef<HTMLInputElement>(null)
  const id = device.device_id

  // Asked when opened, as the camera's firmware or lock state may have changed
  useEffect(() => {
    apiClient.getNnUploadSupport(id).then(setSupport, (err: unknown) =>
      setSupport({ available: true, supported: false, reason: errorText(err, 'The camera did not answer') }))
  }, [id])

  useEffect(() => stage === 'loading'
    ? onEvent<{ device_id: string; progress: number }>('nn_progress', (m) => m.device_id === id && setSdkProgress(m.progress))
    : undefined, [stage, id])

  const load = () => {
    setStage('loading')
    setSdkProgress(0)
    apiClient.loadWeights(id, file!, () => setStage('restarting')).then(() => setStage('done'), (err: unknown) => {
      setError(errorText(err, 'Loading the weights failed'))
      setStage('failed')
    })
  }

  const busy = stage === 'loading' || stage === 'restarting'
  const progress = Math.round(100 * (stage === 'done' ? 1 : stage === 'restarting' ? UPLOADED : sdkProgress * UPLOADED))
  const status = stage === 'restarting' ? 'Waiting for the camera to restart…'
    : sdkProgress >= SDK_WRITING ? 'Writing the weights to the camera…' : 'Sending the package to the camera…'
  const warning = support && !support.supported ? support.reason : streaming ? 'Stop streaming to load weights' : ''
  const canLoad = !!file && !!support?.supported && !streaming
  const title = stage === 'failed' ? 'Loading Failed' : stage === 'done' ? 'Weights Loaded'
    : busy ? 'Loading Weights' : 'Load Your Weights'

  return (
    <>
      <div className="fixed inset-0 bg-black/60 z-40" />
      <div className="fixed inset-0 flex items-center justify-center z-50">
        <div className="bg-gray-900 border border-gray-700 rounded-lg shadow-2xl p-6 max-w-md w-full mx-4"
          data-testid="load-weights-modal">
          <div className="mb-4 flex items-center gap-3">
            <h2 className="text-xl font-bold text-white">{title}</h2>
            <span className="px-2 py-0.5 rounded-full bg-gray-700 text-xs text-gray-200">Object Detection</span>
          </div>

          {(stage === 'setup' || stage === 'failed') && (
            <>
              {/* A failure leaves the dialog open on another package to try */}
              {stage === 'failed' && (
                <div className="p-3 mb-4 bg-red-900/50 border border-red-700 rounded text-sm text-red-200">{error}</div>
              )}
              <p className="text-sm text-gray-300 mb-2">
                Put the package you converted with RealSense Perception (.hkrp) on the camera. The camera's object
                detector then runs with your weights and reports each object it finds, with its distance.
              </p>
              <p className="text-xs text-gray-500 mb-4">
                The camera restarts once the weights are loaded. Keep it connected while it loads.
              </p>

              <div className="text-xs text-gray-500 mb-1">Package (.hkrp)</div>
              <div className="flex gap-2 mb-3">
                <div className="flex-1 min-w-0 px-3 py-2 bg-gray-800 rounded text-sm text-gray-300 truncate"
                  title={file?.name}>
                  {file?.name ?? 'No file selected'}
                </div>
                <button onClick={() => picker.current?.click()}
                  className="px-3 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded text-sm">
                  Browse…
                </button>
                <input ref={picker} type="file" accept=".hkrp" className="hidden" data-testid="load-weights-file"
                  onChange={(e) => { setFile(e.target.files?.[0] ?? null); e.target.value = '' }} />
              </div>

              <dl className="grid grid-cols-[5rem_1fr] gap-y-1 text-xs mb-4">
                {file && (<><dt className="text-gray-500">size</dt>
                  <dd className="text-gray-300">{(file.size / (1024 * 1024)).toFixed(1)} MB</dd></>)}
                <dt className="text-gray-500">camera</dt>
                <dd className="text-gray-300">{device.info.name}  S/N {device.info.serial_number ?? '?'}</dd>
                <dt className="text-gray-500">firmware</dt>
                <dd className="text-gray-300">{device.info.firmware_version ?? '?'}</dd>
              </dl>

              {warning && <p className="text-sm text-amber-300 mb-4">{warning}</p>}

              <div className="flex gap-3">
                <button onClick={onClose}
                  className="flex-1 px-4 py-2 bg-gray-700 hover:bg-gray-600 text-white rounded font-medium">
                  {stage === 'failed' ? 'Close' : 'Cancel'}
                </button>
                <button onClick={load} disabled={!canLoad}
                  title={!file ? 'Browse for a package first' : undefined}
                  className={`flex-1 px-4 py-2 rounded font-medium ${canLoad
                    ? 'bg-rs-blue hover:bg-blue-500 text-white' : 'bg-gray-800 text-gray-500 cursor-not-allowed'}`}>
                  Load
                </button>
              </div>
            </>
          )}

          {(busy || stage === 'done') && (
            <>
              <div className="mb-4 text-sm">
                {stage === 'done' ? (
                  <div className="p-3 bg-green-900/50 border border-green-700 rounded text-green-200">
                    ✓ The camera restarted with your weights
                  </div>
                ) : (
                  <>
                    <div className="text-gray-300 font-semibold">{status}</div>
                    <div className="text-gray-500 text-xs mt-1">Keep the camera connected while it loads.</div>
                  </>
                )}
              </div>

              <div className="mb-6">
                <div className="flex justify-end mb-1 text-sm font-semibold text-white">{progress}%</div>
                <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
                  <div className={`h-full transition-all duration-300 ${stage === 'done' ? 'bg-green-500' : 'bg-rs-blue'}`}
                    style={{ width: `${progress}%` }} data-testid="load-weights-bar" />
                </div>
              </div>

              <button onClick={onClose} disabled={busy} title={busy ? 'Wait for the weights to load' : undefined}
                className={`w-full px-4 py-2 rounded font-medium ${busy
                  ? 'bg-gray-800 text-gray-500 cursor-not-allowed' : 'bg-gray-700 hover:bg-gray-600 text-white'}`}>
                Close
              </button>
            </>
          )}
        </div>
      </div>
    </>
  )
}
