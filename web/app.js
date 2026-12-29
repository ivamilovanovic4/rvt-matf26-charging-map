// The page doesn't know where the API is: it comes from the address, ?api=http://...
const API_URL = new URLSearchParams(location.search).get("api");
const SERBIA_CENTER = [44.0165, 21.0059];


//Page elements:
const status = document.querySelector("#status");

// The map of Serbia, with OpenStreetMap tiles. The markers go into one group, so they are easy to clear.
const map = L.map("map").setView(SERBIA_CENTER, 7);

//OpenStreetMap tiles:
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

//Markers used for chargers - stored in a layerGroup:
const markers = L.layerGroup().addTo(map);

//Helper function for when we have missing data:
const orNA = (value) => {
  if (value === null || value === undefined || value === ""){
    return "N/A";
  }
  return String(value)
};

//Pomocna funkcija za verifikovan podatak ali proveri da li ces da je koristis uopste
const verificationStatus = (value) => {
  if (value === true){
    return "Da";
  }

  if (value === false){
    return "Ne";
  }
  
  return "N/A";
};


//Creation for popup box filled with charger information:
const popupFor = (charger) => {
  const popup = document.createElement("div");

  const rows = [
    ["Naziv", orNA(charger.title)],
    ["Adresa", orNA(charger.addressLine1)],
    ["Grad", orNA(charger.townRaw ?? charger.townNormalized)],
    ["Postanski broj", orNA(charger.postcode)],
    ["Broj prikljucaka", orNA(charger.numberOfPoints)],
    ["Verifikovan", verificationStatus(charger.isRecentlyVerified)],
    ["ID", orNA(charger.chargerId)]
  ];

  for (const [label, value] of rows){
    const row = document.createElement("div");
    row.textContent = `${label}: ${value}`;
    popup.appendChild(row);
  }
  return popup;
};

//Display markers for chargers
const showChargers = (data) => {
  //remove previously showed chargers
  markers.clearLayers();

  //we only take chargers with valid coordinates:
  const validChargers = data.chargers.filter(
    (charger) => charger.latitude != null && charger.longitude != null  
  );

  for (const charger of validChargers) {
    L.marker([Number(charger.latitude), Number(charger.longitude)])
      .bindPopup(popupFor(charger)).addTo(markers);
  }

  if (validChargers.length > 0) {
    map.fitBounds(validChargers.map(
      (charger) => [Number(charger.latitude), Number(charger.longitude)]), 
      {padding: [30,30]});
  } else {
    map.setView(SERBIA_CENTER, 7);
  }

  const displayedChargers = validChargers.length;
  const missingCoordinates = data.chargers.length - displayedChargers;

  status.textContent = `Prikazano ${displayedChargers} punjaca.`;

  if(missingCoordinates > 0){
    status.textContent += ` ${missingCoordinates} punjaca nema validne koordinate, pa nisu prikazani na mapi`;
  }
  
};

const loadChargers = async (town) => {

  if (!town || !town.trim()){
    status.textContent = "Unesite naziv grada.";
    return;
  }

  status.textContent = "Ucitavanje...";

  const response = await fetch(`${API_URL}/chargers?${new URLSearchParams({ town: town.trim(), })}`);
  
  const data = await response.json();

  if(!response.ok) {
    throw new Error(data.error);
  }
  showChargers(data);
};

document.querySelector("#search").addEventListener("submit", (event) => {
  event.preventDefault();

  loadChargers(document.querySelector("#town").value).catch((error) => {
    status.textContent = `Greška: ${error.message}. Detalji su u konzoli browsera.`;
    console.error("Error loading chargers:", error);
  });
});


if (API_URL) {
  document.querySelector("#search").requestSubmit();
} else {
  status.textContent = "Dodaj ?api=<URL iz npm run url> na kraj adrese stranice.";
}

