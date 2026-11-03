document.addEventListener('DOMContentLoaded', () => {
  const markers = JSON.parse(
    document.getElementById('markers-data').textContent
  );
  const map_boundaries = JSON.parse(
    document.getElementById('map-boundaries').textContent
  );
  let map = new maplibregl.Map({
      container: 'map',
      style: 'https://styles.maptoolkit.org/light.json',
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
  map.on('load', () => {
    const coords = markers.map(m => [m.lon, m.lat]);
    map.addSource('route', {
      type: 'geojson',
      data: {
        type: 'Feature',
        geometry: { type: 'LineString', coordinates: coords },
      },
    });
    // add a connecting line between the markers
    map.addLayer({
      id: 'route-line',
      type: 'line',
      source: 'route',
      layout: { 'line-join': 'round', 'line-cap': 'round' },
      paint: {
        'line-color': '#e63946',
        'line-width': 3,
        'line-opacity': 0.85,
      },
    });
    const size = 24;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = size;
  const ctx = canvas.getContext('2d');
  ctx.fillStyle = '#e63946';
  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(size - 4, size / 2);   // tip (points right = line direction)
  ctx.lineTo(4, 4);
  ctx.lineTo(8, size / 2);
  ctx.lineTo(4, size - 4);
  ctx.closePath();
  ctx.stroke();
  ctx.fill();

  map.addImage('arrow', ctx.getImageData(0, 0, size, size));

  map.addLayer({
    id: 'route-arrows',
    type: 'symbol',
    source: 'route',
    layout: {
      'symbol-placement': 'line',
      'symbol-spacing': 80,            // px between arrows
      'icon-image': 'arrow',
      'icon-size': 0.7,
      'icon-rotation-alignment': 'map', // rotate with the line
      'icon-allow-overlap': true,
      'icon-ignore-placement': true,
    },
  });
  });
});