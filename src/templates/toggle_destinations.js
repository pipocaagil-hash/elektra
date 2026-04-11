/**
 * Toggle show/hide destination markers on the map.
 * 
 * FUNCTIONALITY:
 * - When button shows "Mostrar Destinos": clicking it reveals all destination markers on the map
 * - When button shows "Ocultar Destinos": clicking it hides all destination markers, keeping only the start location
 * - Initial state: destinations are hidden (only start marker visible)
 * - Button text and color change based on current state
 * 
 * USAGE:
 * - Include this script after the main map_view.html script
 * - Ensure the button with id="toggle-destinations" exists in the HTML
 * - Ensure translations object is defined with showDestinations/hideDestinations keys
 */
var destinationsVisible = false;

function toggleDestinations() {
    destinationsVisible = !destinationsVisible;
    var toggleBtn = document.getElementById("toggle-destinations");
    var t = translations[currentLanguage];
    
    toggleBtn.textContent = destinationsVisible ? t.hideDestinations : t.showDestinations;
    toggleBtn.classList.toggle("hidden", !destinationsVisible);
    
    if (destinationsVisible) {
        // Show all destination markers
        showAllDestinations();
    } else {
        // Hide all destination markers, keep only start
        hideAllDestinations();
    }
}

function showAllDestinations() {
    var map = document.getElementById("map");
    var markers = map.querySelectorAll(".leaflet-marker-icon");
    for (var i = 0; i < markers.length; i++) {
        markers[i].style.display = "block";
    }
}

function hideAllDestinations() {
    var map = document.getElementById("map");
    var markers = map.querySelectorAll(".leaflet-marker-icon");
    // Hide all markers except the first one (start location)
    for (var i = 1; i < markers.length; i++) {
        markers[i].style.display = "none";
    }
}