import React from 'react';
import { MapContainer, TileLayer, Marker, Popup, Polygon } from 'react-leaflet';
import MarkerClusterGroup from 'react-leaflet-markercluster';

// Mock data centered around Northeast India (Assam, Meghalaya)
const center = [26.1445, 91.7362]; // Guwahati, Assam
const mockTouristLocations = Array.from({ length: 30 }, (_, i) => [
  center[0] + (Math.random() - 0.5) * 2,
  center[1] + (Math.random() - 0.5) * 2,
]);

// Mock High-Risk Zones
const highRiskZones = [
  { 
    positions: [[25.57, 91.89], [25.6, 91.92], [25.57, 91.95], [25.54, 91.92]],
    name: "Restricted Forest Area"
  },
  { 
    positions: [[26.5, 92.2], [26.52, 92.25], [26.48, 92.28]],
    name: "Wildlife Sanctuary Border"
  }
];

const TouristMap = ({ touristLocations = [] }) => {
  return (
    <MapContainer 
      center={center} 
      zoom={9} 
      style={{ height: '100%', width: '100%', borderRadius: '0.75rem' }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      />

      <MarkerClusterGroup>
        {touristLocations.map((loc, idx) => (
          <Marker key={idx} position={[loc.lat, loc.lng]}>
            <Popup>A tourist is here.</Popup>
          </Marker>
        ))}
      </MarkerClusterGroup>

      {highRiskZones.map((zone, idx) => (
         <Polygon 
           key={idx}
           pathOptions={{ color: 'red', fillColor: 'red', fillOpacity: 0.2 }}
           positions={zone.positions}
         >
            <Popup>{zone.name}</Popup>
         </Polygon>
      ))}

    </MapContainer>
  );
};

export default TouristMap;