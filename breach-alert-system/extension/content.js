// Content script for Breach Alert System Chrome Extension
// Injects warning banner on pages with known data breaches

(function() {
  'use strict';

  // Get current domain
  const currentDomain = window.location.hostname.replace(/^www\./, '');
  
  // Check if we've already shown a banner for this domain
  const bannerShownKey = `breachBannerShown_${currentDomain}`;
  
  // Check if banner was already dismissed
  if (sessionStorage.getItem(bannerShownKey)) {
    return;
  }

  // Function to create and inject warning banner
  function injectWarningBanner() {
    // Create banner element
    const banner = document.createElement('div');
    banner.id = 'breach-alert-banner';
    banner.style.cssText = `
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
      color: white;
      padding: 16px 20px;
      z-index: 999999;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
      font-size: 14px;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
      display: flex;
      align-items: center;
      justify-content: space-between;
      animation: slideDown 0.3s ease-out;
    `;

    // Add animation keyframes
    const style = document.createElement('style');
    style.textContent = `
      @keyframes slideDown {
        from {
          transform: translateY(-100%);
          opacity: 0;
        }
        to {
          transform: translateY(0);
          opacity: 1;
        }
      }
      @keyframes slideUp {
        from {
          transform: translateY(0);
          opacity: 1;
        }
        to {
          transform: translateY(-100%);
          opacity: 0;
        }
      }
    `;
    document.head.appendChild(style);

    // Banner content
    banner.innerHTML = `
      <div style="display: flex; align-items: center; gap: 12px;">
        <span style="font-size: 24px;">⚠️</span>
        <div>
          <strong style="display: block; margin-bottom: 2px;">Security Alert: Known Data Breach</strong>
          <span style="opacity: 0.9;">This site has a known data breach — avoid entering credentials</span>
        </div>
      </div>
      <button id="breach-alert-dismiss" style="
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.3);
        color: white;
        padding: 8px 16px;
        border-radius: 4px;
        cursor: pointer;
        font-size: 13px;
        font-weight: 500;
        transition: all 0.2s;
      ">Dismiss</button>
    `;

    // Insert banner at the top of the page
    document.documentElement.insertBefore(banner, document.documentElement.firstChild);

    // Push body down to account for banner
    document.body.style.paddingTop = `${banner.offsetHeight}px`;

    // Add dismiss functionality
    const dismissButton = document.getElementById('breach-alert-dismiss');
    dismissButton.addEventListener('click', () => {
      banner.style.animation = 'slideUp 0.3s ease-out';
      setTimeout(() => {
        banner.remove();
        document.body.style.paddingTop = '0';
        sessionStorage.setItem(bannerShownKey, 'true');
      }, 300);
    });

    // Add hover effect to dismiss button
    dismissButton.addEventListener('mouseenter', () => {
      dismissButton.style.background = 'rgba(255, 255, 255, 0.3)';
    });
    dismissButton.addEventListener('mouseleave', () => {
      dismissButton.style.background = 'rgba(255, 255, 255, 0.2)';
    });
  }

  // Check if current domain is breached
  chrome.runtime.sendMessage(
    { action: 'checkDomain', domain: currentDomain },
    (response) => {
      if (response && response.isBreached) {
        console.log(`Breach detected for domain: ${currentDomain}`);
        // Wait for DOM to be ready
        if (document.readyState === 'loading') {
          document.addEventListener('DOMContentLoaded', injectWarningBanner);
        } else {
          injectWarningBanner();
        }
      }
    }
  );

  // Also check storage directly as fallback
  chrome.storage.local.get(['breachedDomains'], (result) => {
    const breachedDomains = result.breachedDomains || [];
    const normalizedDomain = currentDomain.toLowerCase();
    
    if (breachedDomains.includes(normalizedDomain)) {
      console.log(`Breach detected via storage for domain: ${currentDomain}`);
      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', injectWarningBanner);
      } else {
        injectWarningBanner();
      }
    }
  });

})();
