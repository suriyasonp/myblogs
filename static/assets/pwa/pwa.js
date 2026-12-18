(() => {
    "use strict";
    const config = document.currentScript.dataset;
    const isThai = document.documentElement.lang.toLowerCase().startsWith("th");
    const t = (th, en) => isThai ? th : en;
    const appleMobile = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
        (/Mac/.test(navigator.platform) && navigator.maxTouchPoints > 1);
    const standalone = matchMedia("(display-mode: standalone)").matches ||
        navigator.standalone === true;
    const host = document.querySelector(".sidebar.left-sidebar") || document.querySelector("main");
    if (!host) return;

    const install = t("ติดตั้งบน iPhone หรือ iPad: เปิดเมนูแชร์ เลือก «เพิ่มไปยังหน้าจอโฮม» แล้วเปิด TECHFOR จากไอคอน",
        "On iPhone or iPad, open the Share menu, choose Add to Home Screen, then open TECHFOR from its icon.");
    const unavailable = t("เบราว์เซอร์นี้ไม่รองรับการแจ้งเตือน แต่ยังอ่านบทความได้ตามปกติ",
        "This browser does not support notifications. You can still browse all articles.");
    const denied = t("ระบบบล็อกการแจ้งเตือน ให้ตรวจการตั้งค่าการแจ้งเตือนของเบราว์เซอร์หรืออุปกรณ์",
        "Notifications are blocked. Check your browser or device notification settings.");
    const error = t("เชื่อมต่อบริการแจ้งเตือนไม่สำเร็จ ลองใหม่อีกครั้งภายหลัง",
        "Could not reach the notification service. Try again later.");
    const appId = config.pushApp;
    const hasApp = /^[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(appId);
    if (!hasApp && (!appleMobile || standalone)) return;

    const panel = document.createElement("aside");
    panel.className = "techfor-pwa";
    panel.setAttribute("aria-label", t("แอปและการแจ้งเตือน TECHFOR", "TECHFOR app and notifications"));
    const button = document.createElement("button");
    button.type = "button";
    const status = document.createElement("p");
    status.setAttribute("role", "status");
    panel.append(button, status);
    const header = host.querySelector(":scope > header");
    if (header) header.after(panel);
    else host.prepend(panel);
    const info = (message) => {
        status.textContent = message;
        status.hidden = !message;
    };
    const hideButton = (message) => {
        button.hidden = true;
        info(message);
    };
    if (appleMobile && !standalone) {
        hideButton(install);
        return;
    }
    if (!window.isSecureContext || !("Notification" in window) ||
        !("PushManager" in window) || !("serviceWorker" in navigator)) {
        hideButton(unavailable);
        return;
    }

    let sdk;
    let loading = false;
    let busy = false;
    const key = "techfor:webpush:" + appId;
    const canManage = () => {
        try { return localStorage.getItem(key) === "1"; } catch { return false; }
    };
    const markSetup = () => {
        try { localStorage.setItem(key, "1"); } catch { /* unavailable in this browser */ }
    };
    const render = () => {
        if (Notification.permission === "denied") {
            hideButton(denied);
            return;
        }
        const optedIn = sdk?.User.PushSubscription.optedIn === true;
        button.hidden = false;
        button.disabled = busy || loading;
        button.textContent = optedIn ? t("หยุดรับแจ้งเตือน", "Stop notifications") :
            sdk ? t("อนุญาตแจ้งเตือนบทความใหม่", "Allow new article notifications") :
                t("ตั้งค่าการแจ้งเตือนบทความใหม่", "Set up new article alerts");
        info(optedIn ? t("เปิดแจ้งเตือนบทความใหม่บนอุปกรณ์นี้แล้ว", "Article alerts are on for this device.") :
            sdk ? t("กดอนุญาตเพื่อรับแจ้งเตือนบนอุปกรณ์นี้", "Choose Allow to receive alerts on this device.") :
                t("ใช้ OneSignal ส่งแจ้งเตือนเมื่อคุณเลือกเปิด", "Notifications are delivered by OneSignal if you opt in."));
    };

    const init = () => {
        if (loading || sdk) return;
        loading = true;
        render();
        const script = document.createElement("script");
        script.src = "https://cdn.onesignal.com/sdks/web/v16/OneSignalSDK.page.js";
        const failure = () => {
            loading = false;
            render();
            info(error);
            script.remove();
        };
        script.addEventListener("error", failure, {once: true});
        const queue = window.OneSignalDeferred = window.OneSignalDeferred || [];
        const initialize = async (client) => {
            try {
                await client.init({
                    appId,
                    serviceWorkerPath: config.pushWorker,
                    serviceWorkerParam: {scope: new URL(".", new URL(config.pushWorker, location.href)).pathname},
                    autoRegister: false,
                    notifyButton: {enable: false},
                    welcomeNotification: {disable: true},
                    promptOptions: {slidedown: {prompts: [{type: "push", autoPrompt: false}]}}
                });
                if (!client.Notifications.isPushSupported()) {
                    hideButton(unavailable);
                    return;
                }
                sdk = client;
                markSetup();
                sdk.User.PushSubscription.addEventListener("change", render);
                sdk.Notifications.addEventListener("permissionChange", render);
                loading = false;
                render();
            } catch {
                // A partially initialized SDK cannot safely be initialized twice.
                hideButton(error);
            }
        };
        queue.push(initialize);
        script.addEventListener("error", () => {
            const index = queue.indexOf(initialize);
            if (index >= 0) queue.splice(index, 1);
        }, {once: true});
        document.head.append(script);
    };

    button.addEventListener("click", async () => {
        if (!sdk) {
            init();
            return;
        }
        if (busy) return;
        busy = true;
        let failed = false;
        try {
            const subscription = sdk.User.PushSubscription;
            // Invoke directly from the click: iOS/iPadOS requires a user gesture.
            const change = subscription.optedIn ? subscription.optOut() : subscription.optIn();
            render();
            await change;
        } catch {
            failed = true;
        } finally {
            busy = false;
            render();
            if (failed) info(error);
        }
    });
    render();
    if (canManage() && Notification.permission !== "denied") init();
})();
