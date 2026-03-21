document.addEventListener('DOMContentLoaded', function () {

    const modalElement = document.getElementById('confirmLocationModal');

    if (modalElement) {
        const modal = new bootstrap.Modal(modalElement);
        modal.show();
        document.getElementById('confirmBtn').addEventListener('click', function () {
            console.log('Confirm button clicked');
            const confirmed_location_name = JSON.parse(
                document.getElementById('confirmed_location_name').textContent
            );
            const confirmed_lat = JSON.parse(
                document.getElementById('confirmed_lat').textContent
            );
            const confirmed_lon = JSON.parse(
                document.getElementById('confirmed_lon').textContent
            );

            document.querySelector('[name=confirmed_location_name]').value = confirmed_location_name;
            document.querySelector('[name=confirmed_lat]').value = confirmed_lat;
            document.querySelector('[name=confirmed_lon]').value = confirmed_lon;

            document.querySelector('#checkinForm').submit();
        });
    }

});