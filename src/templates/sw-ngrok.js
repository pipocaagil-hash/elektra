/**
 * Service Worker — ngrok browser warning bypass
 * Injects 'ngrok-skip-browser-warning' header on all requests when running via ngrok.
 * Only active when hostname contains 'ngrok' — no effect on localhost.
 */

self.addEventListener('fetch', function(event) {
    const url = new URL(event.request.url);

    // Only intercept when running through ngrok
    if (!url.hostname.includes('ngrok')) return;

    const modifiedRequest = new Request(event.request, {
        headers: new Headers({
            ...Object.fromEntries(event.request.headers.entries()),
            'ngrok-skip-browser-warning': 'true'
        })
    });

    event.respondWith(fetch(modifiedRequest));
});
