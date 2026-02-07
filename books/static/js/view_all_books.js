const map = new maplibregl.Map({
    container: 'map',
    style: 'https://demotiles.maplibre.org/globe.json',
    center: [12.550343, 55.665957],
    zoom: 2
  });
const marker = new maplibregl.Marker({color: "#f70505"})
    .setLngLat([12.550343, 55.665957])
    .addTo(map);