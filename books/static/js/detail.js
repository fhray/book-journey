let mapVar = true;
let map;

document.addEventListener('DOMContentLoaded', () => {
  map = new maplibregl.Map({
      container: 'map',
      style: 'https://demotiles.maplibre.org/style.json',
      center: [12.550343, 55.665957],
      zoom: 2,
      renderWorldCopies: false,
    });
});