let mapVar = true;
let map;

document.addEventListener('DOMContentLoaded', () => {
  const context = JSON.parse(
    document.getElementById('context-data').textContent
  );
  let markers = context.books
  let focused = context.focused ? parseInt(context.focused) : -1;
  let focused_book = context.books[0]; // Default to the first book if no focused book is specified
  if (focused >= 1) {
    focused_book = context.books[focused - 1];
  }
  map = new maplibregl.Map({
      container: 'map',
      style: 'https://demotiles.maplibre.org/globe.json',
      center: [focused_book.lon, focused_book.lat],
      zoom: 3,
      renderWorldCopies: false,
    });
  markers.forEach(m => {
    const el = document.createElement('div');
    el.className = 'book-marker';
    el.textContent = '📕'; // or '📚' / '📕'
    let newMarker = new maplibregl.Marker({ element: el, anchor: 'top' })
      .setLngLat([m.lon, m.lat])
      .setPopup(
        new maplibregl.Popup().setHTML("<b>" + m.author + ": "+ m.title + "</b><br> (" + m.location_name + ")")
      )
      .addTo(map)
    if(focused >= 1 && m === focused_book) {
      newMarker.togglePopup(); // Open the popup by default for the focused book
    }
  });
  map.addControl(new maplibregl.FullscreenControl());
});

function toggleMapStyle() {
  mapVar = !mapVar;
  const newStyle = mapVar 
    ? 'https://demotiles.maplibre.org/globe.json' 
    : 'https://tiles.openfreemap.org/styles/bright';
  map.setStyle(newStyle);
}