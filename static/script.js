function searchWeather() {
    const latInput = document.getElementById('latInput');
    const lonInput = document.getElementById('lonInput');
    const statusMsg = document.getElementById('statusMsg');

    const lat = latInput.value.trim();
    const lon = lonInput.value.trim();

    // Debugging: This prints to your browser console (F12) so you can see if it runs
    console.log("Searching for:", lat, lon);

    if (!lat || !lon) {
        alert("Please enter both Latitude and Longitude.");
        return;
    }

    // Optional: Basic validation
    if (lat < -90 || lat > 90 || lon < -180 || lon > 180) {
        alert("Invalid coordinates. Latitude must be -90 to 90, Longitude -180 to 180.");
        return;
    }

    statusMsg.classList.remove('hidden');
    statusMsg.innerText = `Fetching weather for ${lat}, ${lon}...`;

    // Redirect to the new URL pattern
    setTimeout(() => {
        window.location.href = `/weather/${lat}/${lon}`;
    }, 500);
}