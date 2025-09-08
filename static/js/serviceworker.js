// Service Worker ساده بدون کش
self.addEventListener('install', function(event) {
    console.log('Service Worker نصب شد');
    self.skipWaiting();
});

self.addEventListener('activate', function(event) {
    console.log('Service Worker فعال شد');
    self.clients.claim();
});

self.addEventListener('fetch', function(event) {
    // اگر درخواست HTML است، همیشه از شبکه بگیر
    if (event.request.mode === 'navigate') {
        event.respondWith(fetch(event.request).catch(() => {
            return new Response('<h1>آفلاین هستید</h1>', { headers: { 'Content-Type': 'text/html' } });
        }));
        return;
    }

    // بقیه فایل‌ها را مستقیم از شبکه بگیر
    event.respondWith(fetch(event.request).catch(() => {
        return new Response('فایل قابل دسترس نیست', { headers: { 'Content-Type': 'text/plain' } });
    }));
});
