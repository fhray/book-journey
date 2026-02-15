let mapVar = true;
let map;

document.addEventListener('DOMContentLoaded', () => {
  const markers = JSON.parse(
    document.getElementById('markers-data').textContent
  );
  map = new maplibregl.Map({
      container: 'map',
      style: 'https://demotiles.maplibre.org/globe.json',
      center: [12.550343, 55.665957],
      zoom: 2,
      renderWorldCopies: false,
    });
  markers.forEach(m => {
    new maplibregl.Marker({color: "#000000"})
      .setLngLat([m.lon, m.lat])
      // .setPopup(
      //   new maplibregl.Popup().setText("Hi")
      // )
      .addTo(map);
  });
  map.addControl(new maplibregl.FullscreenControl());
});

function toggleMapStyle() {
  mapVar = !mapVar;
  const newStyle = mapVar 
    ? 'https://demotiles.maplibre.org/globe.json' 
    : 'https://demotiles.maplibre.org/style.json';
  map.setStyle(newStyle);
}