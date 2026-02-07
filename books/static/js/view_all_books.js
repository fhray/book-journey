document.addEventListener('DOMContentLoaded', () => {
  const markers = JSON.parse(
    document.getElementById('markers-data').textContent
  );
  const map = new maplibregl.Map({
      container: 'map',
      style: 'https://demotiles.maplibre.org/globe.json',
      center: [12.550343, 55.665957],
      zoom: 2
    });
  markers.forEach(m => {
    new maplibregl.Marker({color: "#000000"})
      .setLngLat([m.lon, m.lat])
      .setPopup(
        new maplibregl.Popup().setText("Hi")
      )
      .addTo(map);
  });
});