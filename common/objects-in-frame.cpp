// License: Apache 2.0. See LICENSE file in root directory.
// Copyright(c) 2026 RealSense, Inc. All Rights Reserved.

#include "objects-in-frame.h"

#include <algorithm>


std::string object_type_to_string( object_type type )
{
    switch( type )
    {
        case object_type::person: return "Person";
        case object_type::face: return "Face";
        default: return "Other";
    }
}


std::string object_class_label( std::string const & class_names, int class_id )
{
    size_t start = 0;
    for( int i = 0; class_id >= 0 && start <= class_names.size(); ++i )
    {
        size_t const end = std::min( class_names.find( ',', start ), class_names.size() );
        if( i == class_id )
        {
            auto const name = class_names.substr( start, end - start );
            auto const first = name.find_first_not_of( ' ' );
            if( first != std::string::npos )
                return name.substr( first, name.find_last_not_of( ' ' ) - first + 1 );
            break;
        }
        start = end + 1;
    }
    return object_type_to_string( static_cast< object_type >( class_id ) );
}
