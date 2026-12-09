let mapVar = true;
let map;
let activeBook = null;
let currentPopup = null;
const markerEls = new Map();

const EMPTY = { type: 'FeatureCollection', features: [] };

function addHistoryLayers() {
  // Reset state, since a new style starts without our source/layers
  activeBook = null;
  updateMarkerStates();

  if (!map.getSource('history')) {
    map.addSource('history', { type: 'geojson', data: EMPTY });
  }

  if (!map.hasImage('arrow')) {
    const size = 24;
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = size;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#e63946';
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(size - 4, size / 2);
    ctx.lineTo(4, 4);
    ctx.lineTo(8, size / 2);
    ctx.lineTo(4, size - 4);
    ctx.closePath();
    ctx.stroke();
    ctx.fill();
    map.addImage('arrow', ctx.getImageData(0, 0, size, size));
  }

  if (!map.getLayer('history-line')) {
    map.addLayer({
      id: 'history-line',
      type: 'line',
      source: 'history',
      filter: ['==', '$type', 'LineString'],
      layout: { 'line-join': 'round', 'line-cap': 'round' },
      paint: { 'line-color': '#e63946', 'line-width': 3, 'line-opacity': 0.85 },
    });
  }
  if (!map.getLayer('history-points')) {
    map.addLayer({
      id: 'history-points',
      type: 'circle',
      source: 'history',
      filter: ['==', '$type', 'Point'],
      paint: {
        'circle-radius': 6,
        'circle-color': '#ffffff',
        'circle-stroke-color': '#e63946',
        'circle-stroke-width': 3,
      },
    });
  }

  if (!map.getLayer('history-arrows')) {
    map.addLayer({
      id: 'history-arrows',
      type: 'symbol',
      source: 'history',
      layout: {
        'symbol-placement': 'line',
        'symbol-spacing': 80,
        'icon-image': 'arrow',
        'icon-size': 0.7,
        'icon-rotation-alignment': 'map',
        'icon-allow-overlap': true,
        'icon-ignore-placement': true,
      },
    });
  }
}

function trackPopup(popup) {
  popup.on('open', () => {
    if (currentPopup && currentPopup !== popup) currentPopup.remove();
    currentPopup = popup;
  });
  popup.on('close', () => {
    if (currentPopup === popup) currentPopup = null;
  });
  return popup;
}

function clearLocationHistory() {
  activeBook = null;
  const src = map.getSource('history');
  if (src) src.setData(EMPTY);
  updateMarkerStates();
}

function toggleLocationHistory(book) {
  // if (activeBook === book) {
  //   clearLocationHistory();
  //   return;
  // }

  const coords = []
  const pointFeatures = []
  book.location_history.forEach(b => {
    coords.push([b.lon, b.lat]);
    pointFeatures.push({
      type: 'Feature',
      geometry: { type: 'Point', coordinates: [b.lon, b.lat] },
      properties: { locationName: b.locationName, date: b.date },
    });
  })
  coords.push([book.lon, book.lat]);

  if (coords.length < 2) {
    clearLocationHistory();
    return;
  }

  activeBook = book;
  updateMarkerStates();
  map.getSource('history').setData({
    type: 'FeatureCollection',
    features: [
      {
        type: 'Feature',
        geometry: { type: 'LineString', coordinates: coords },
        properties: {},
      },
      ...pointFeatures,
    ],
  });
  // fit the map to the location history
  const bounds = coords.reduce(
    (b, c) => b.extend(c),
    new maplibregl.LngLatBounds(coords[0], coords[0])
  );
  map.fitBounds(bounds, { padding: 80, maxZoom: 8 });
}

function toggleMapStyle() {
  mapVar = !mapVar;
  const newStyle = mapVar
    ? 'https://demotiles.maplibre.org/globe.json'
    : 'https://styles.maptoolkit.org/light.json';
  map.setStyle(newStyle); // 'style.load' below re-adds the layers
}

function updateMarkerStates() { // dim all non-active books, this is for a grouped marker
  markerEls.forEach((books, el) => {
    const dimmed = activeBook !== null && !books.includes(activeBook);
    el.classList.toggle('book-marker-dimmed', dimmed);
  });
}

function p(cls, text) {
  const e = document.createElement('p');
  e.className = cls;
  e.textContent = text;
  return e;
}

function renderPopup(popup, books, selected) {
  const box = document.createElement('div');

  if (selected) {
    // Details of one book, with a way back to the list if several share the spot
    if (books.length > 1) {
      const back = document.createElement('button');
      back.type = 'button';
      back.className = 'book-popup-back';
      back.textContent = '← ' + books.length + ' books here';
      back.addEventListener('click', () => {
        clearLocationHistory();
        renderPopup(popup, books, null);
      });
      box.appendChild(back);
    }
    box.append(
      p('book-popup-title', selected.title),
      p('book-popup-author', selected.author),
      p('book-popup-location', '📍 ' + selected.location_name)
    );
  } else {
    // List of books at this location
    box.appendChild(
      p('book-popup-location', '📍 ' + books[0].location_name + ' · ' + books.length + ' books')
    );
    const list = document.createElement('ul');
    list.className = 'book-popup-list';
    books.forEach(b => {
      const li = document.createElement('li');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = b.title + ' (' + b.author + ')';
      btn.addEventListener('click', () => {
        toggleLocationHistory(b);
        renderPopup(popup, books, b);
      });
      li.appendChild(btn);
      list.appendChild(li);
    });
    box.appendChild(list);
  }
  popup.setDOMContent(box);
}

document.addEventListener('DOMContentLoaded', () => {
  const context = JSON.parse(
    document.getElementById('context-data').textContent
  );
  const markers = context.books;
  const focused = context.focused ? parseInt(context.focused) : -1;
  let focused_book = markers[0];
  if (focused >= 1) {
    focused_book = markers[focused - 1];
  }
  map = new maplibregl.Map({
    container: 'map',
    style: 'https://demotiles.maplibre.org/globe.json',
    center: [focused_book.lon, focused_book.lat],
    zoom: 3,
    renderWorldCopies: false,
  });

  map.addControl(new maplibregl.FullscreenControl());

  // Runs on first load and after every setStyle()
  map.on('style.load', addHistoryLayers);

  map.on('click', 'history-points', e => {
    const { locationName, date } = e.features[0].properties;
    trackPopup(new maplibregl.Popup())
      .setLngLat(e.features[0].geometry.coordinates)
      .setHTML(
        '<p class="book-popup-location">📍 ' + locationName + '</p>' +
        '<p class="book-popup-author">on ' + date + '</p>'
      )
      .addTo(map);
  });
  map.on('mouseenter', 'history-points', () => {
    map.getCanvas().style.cursor = 'pointer';
  });
  map.on('mouseleave', 'history-points', () => {
    map.getCanvas().style.cursor = '';
  });

  // Clicking empty map clears the line (but not when clicking a dot)
  map.on('click', e => {
    const hit = map.queryRenderedFeatures(e.point, { layers: ['history-points'] });
    if (!hit.length) clearLocationHistory();
  });

  // Group books that share a location (rounded so near-identical coordinates match too)
  const groups = new Map();
  markers.forEach(m => {
    const key = Number(m.lon).toFixed(4) + ',' + Number(m.lat).toFixed(4);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(m);
  });

  groups.forEach(books => {
    const el = document.createElement('div');
    el.className = 'book-marker';

    if (books.length > 1) {
      const badge = document.createElement('span');
      badge.className = 'book-marker-count';
      badge.textContent = books.length;
      el.appendChild(badge);
    }
    markerEls.set(el, books);

    const popup = trackPopup(
      new maplibregl.Popup({ offset: 14, closeButton: true })
    );
    const marker = new maplibregl.Marker({ element: el, anchor: 'center' })
      .setLngLat([books[0].lon, books[0].lat])
      .setPopup(popup)
      .addTo(map);

    // Initial content: single book -> details, several -> list
    renderPopup(popup, books, books.length === 1 ? books[0] : null);

    if (focused >= 1 && books.includes(focused_book)) {
      renderPopup(popup, books, focused_book);
      marker.togglePopup();
    }

    el.addEventListener('click', e => {
      e.stopPropagation();
      if (books.length === 1) {
        toggleLocationHistory(books[0]);
      } else {
        // Reopen on the active book if it's from this stack, otherwise on the list
        renderPopup(popup, books, books.includes(activeBook) ? activeBook : null);
      }
      marker.togglePopup();
    });
  });
  if (focused >= 1) {
    map.once('load', () => toggleLocationHistory(focused_book));
  }
});