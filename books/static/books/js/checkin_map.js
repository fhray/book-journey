const pending_lat = JSON.parse(
    document.getElementById('pending_lat').textContent
);
const pending_lon = JSON.parse(
    document.getElementById('pending_lon').textContent
);
document.addEventListener('DOMContentLoaded', function () {
    const modalElement = document.getElementById('confirmLocationModal');
    if (modalElement) {
        map2 = new maplibregl.Map({
            container: 'map2',
            style: 'https://tiles.openfreemap.org/styles/bright',
            center: [pending_lon, pending_lat],
            zoom: 2,
            renderWorldCopies: false,
        });
        new maplibregl.Marker({color: "#000000"})
            .setLngLat([pending_lon, pending_lat])
            .addTo(map2);
    }
});