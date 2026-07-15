// Background service worker for Breach Alert System Chrome Extension
// Fetches breach data from HIBP API and stores breached domains

const HIBP_API_URL = 'https://haveibeenpwned.com/api/v3/breaches';
const STORAGE_KEY = 'breachedDomains';
const UPDATE_ALARM_NAME = 'dailyUpdate';

// Fetch breach data from HIBP API
async function fetchBreachData() {
  try {
    console.log('Fetching breach data from HIBP API...');
    
    const response = await fetch(HIBP_API_URL, {
      method: 'GET',
      headers: {
        'User-Agent': 'Breach-Alert-Extension/1.0',
        'Accept': 'application/json'
      }
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const breaches = await response.json();
    
    // Extract domains from breach data
    const domains = breaches
      .filter(breach => breach.Domain)
      .map(breach => breach.Domain.toLowerCase())
      .filter((domain, index, self) => self.indexOf(domain) === index); // Remove duplicates

    console.log(`Found ${domains.length} breached domains`);

    // Store in chrome.storage.local
    await chrome.storage.local.set({
      [STORAGE_KEY]: domains,
      lastUpdated: Date.now()
    });

    console.log('Breach data updated successfully');
    
  } catch (error) {
    console.error('Error fetching breach data:', error);
    // If fetch fails, try to use cached data
    const cached = await chrome.storage.local.get([STORAGE_KEY]);
    if (cached[STORAGE_KEY]) {
      console.log('Using cached breach data');
    }
  }
}

// Check if current domain is breached
async function checkDomainBreach(domain) {
  try {
    const data = await chrome.storage.local.get([STORAGE_KEY, 'lastUpdated']);
    const breachedDomains = data[STORAGE_KEY] || [];
    
    // Normalize domain for comparison
    const normalizedDomain = domain.toLowerCase().replace(/^www\./, '');
    
    return breachedDomains.includes(normalizedDomain);
  } catch (error) {
    console.error('Error checking domain breach:', error);
    return false;
  }
}

// Set up alarm for daily updates
function setupAlarm() {
  chrome.alarms.create(UPDATE_ALARM_NAME, {
    periodInMinutes: 1440 // 24 hours
  });
  console.log('Daily update alarm set');
}

// Event listeners
chrome.runtime.onInstalled.addListener(async (details) => {
  console.log('Breach Alert Extension installed/updated');
  
  // Initial fetch on install
  await fetchBreachData();
  
  // Set up daily alarm
  setupAlarm();
});

chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name === UPDATE_ALARM_NAME) {
    console.log('Daily update alarm triggered');
    await fetchBreachData();
  }
});

// Listen for messages from content script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'checkDomain') {
    checkDomainBreach(request.domain).then(isBreached => {
      sendResponse({ isBreached });
    });
    return true; // Indicates async response
  }
  
  if (request.action === 'forceUpdate') {
    fetchBreachData().then(() => {
      sendResponse({ success: true });
    });
    return true;
  }
});

// Initial fetch on startup
chrome.runtime.onStartup.addListener(async () => {
  console.log('Extension started, checking for updates...');
  await fetchBreachData();
});
