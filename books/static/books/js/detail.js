document.addEventListener('DOMContentLoaded', () => {
  const markers = JSON.parse(
    document.getElementById('markers-data').textContent
  );
  const map_boundaries = JSON.parse(
    document.getElementById('map-boundaries').textContent
  );
  let map = new maplibregl.Map({
      container: 'map',
      style: 'https://demotiles.maplibre.org/style.json',
      zoom: 2,
      renderWorldCopies: false,
    });
  markers.forEach(m => {
    new maplibregl.Marker({color: "#000000"})
      .setLngLat([m.lon, m.lat])
      .setPopup(
        new maplibregl.Popup().setText(m.name + " on " + m.date)
      )
      .addTo(map);
  });
  map.addControl(new maplibregl.FullscreenControl());
  map.fitBounds([
            [map_boundaries.min_lon, map_boundaries.min_lat],
            [map_boundaries.max_lon, map_boundaries.max_lat]
        ]);
});