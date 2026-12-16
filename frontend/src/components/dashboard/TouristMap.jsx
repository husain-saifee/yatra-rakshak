import React from "react";
import { MapContainer, TileLayer, Marker, Popup, Polygon } from "react-leaflet";
import MarkerClusterGroup from "react-leaflet-markercluster";

const DEFAULT_CENTER = [26.1445, 92.4]; // Central Assam / Meghalaya view

const TouristMap = ({ touristLocations = [], highRiskZones = [] }) => {
  return (
    <MapContainer
      center={DEFAULT_CENTER}
      zoom={7}
      style={{ height: "100%", width: "100%", borderRadius: "0.75rem" }}
    >
      <TileLayer
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
      />

      <MarkerClusterGroup>
        {touristLocations.map((loc, idx) => {
          const lat = loc.lat ?? loc.latitude;
          const lng = loc.lng ?? loc.longitude;
          if (typeof lat !== "number" || typeof lng !== "number") return null;
          return (
            <Marker key={loc.tourist_id || idx} position={[lat, lng]}>
              <Popup>
                <strong>{loc.tourist_name || "Tourist"}</strong>
                <br />
                Safety Score: {loc.safety_score ?? "N/A"}/100
                <br />
                Status: {loc.status || "active"}
              </Popup>
            </Marker>
          );
        })}
      </MarkerClusterGroup>

      {highRiskZones.map((zone, idx) =>
        Array.isArray(zone.polygon) ? (
          <Polygon
            key={zone.name || idx}
            pathOptions={{ color: "#dc2626", fillColor: "#ef4444", fillOpacity: 0.2 }}
            positions={zone.polygon}
          >
            <Popup>
              <strong>{zone.name}</strong>
              <br />
              Risk Level: {zone.risk_level}/10 &bull; Active Alerts: {zone.recent_incidents}
            </Popup>
          </Polygon>
        ) : null
      )}
    </MapContainer>
  );
};

export default TouristMap;
