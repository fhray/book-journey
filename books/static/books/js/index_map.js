let map;

document.addEventListener('DOMContentLoaded', () => {
  const markers = JSON.parse(
    document.getElementById('markers-data').textContent
  );
  console.log("markers", markers)
  last_marker = markers[markers.length - 1];
  map = new maplibregl.Map({
      container: 'map',
      style: 'https://tiles.openfreemap.org/styles/bright',
      center: [last_marker.lon, last_marker.lat],
      zoom: 2,
      renderWorldCopies: false,
    });
  markers.forEach(m => {
    new maplibregl.Marker({color: "#000000"})
      .setLngLat([m.lon, m.lat])
      .setPopup(
        new maplibregl.Popup().setText(m.author + ": " + m.title)
      )
      .addTo(map);
  });
  map.addControl(new maplibregl.FullscreenControl());
});