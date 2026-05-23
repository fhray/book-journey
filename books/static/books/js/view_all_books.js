let mapVar = true;
let map;

document.addEventListener('DOMContentLoaded', () => {
  const markers = JSON.parse(
    document.getElementById('markers-data').textContent
  );
  let last_marker = markers[markers.length - 1];
  map = new maplibregl.Map({
      container: 'map',
      style: 'https://demotiles.maplibre.org/globe.json',
      center: [last_marker.lon, last_marker.lat],
      zoom: 3,
      renderWorldCopies: false,
    });
  markers.forEach(m => {
    new maplibregl.Marker({color: "#000000"})
      .setLngLat([m.lon, m.lat])
      .setPopup(
        new maplibregl.Popup().setHTML("<b>" + m.author + ": "+ m.title + "</b><br> (" + m.location_name + ")")
      )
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