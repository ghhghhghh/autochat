"use strict";
const electron = require("electron");
const path = require("path");
const child_process = require("child_process");
const http = require("http");
function _interopNamespaceDefault(e) {
  const n = Object.create(null, { [Symbol.toStringTag]: { value: "Module" } });
  if (e) {
    for (const k in e) {
      if (k !== "default") {
        const d = Object.getOwnPropertyDescriptor(e, k);
        Object.defineProperty(n, k, d.get ? d : {
          enumerable: true,
          get: () => e[k]
        });
      }
    }
  }
  n.default = e;
  return Object.freeze(n);
}
const http__namespace = /* @__PURE__ */ _interopNamespaceDefault(http);
console.log("[Main] Starting Electron app...");
console.log("[Main] App is packaged:", electron.app.isPackaged);
console.log("[Main] __dirname:", __dirname);
console.log("[Main] VITE_DEV_SERVER_URL:", process.env["VITE_DEV_SERVER_URL"]);
let mainWindow = null;
let backendProcess = null;
const viewPool = /* @__PURE__ */ new Map();
let currentViewKey = null;
const LEFT_NAV_WIDTH = 60;
const TOP_BAR_HEIGHT = 48;
const TOOLBAR_HEIGHT = 40;
function safeLog(...args) {
  try {
    console.log(...args);
  } catch (e) {
  }
}
function safeError(...args) {
  try {
    console.error(...args);
  } catch (e) {
  }
}
async function waitForBackendReady(maxAttempts = 30, interval = 1e3) {
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try {
      const response = await new Promise((resolve) => {
        const req = http__namespace.get("http://127.0.0.1:5000/health", (res) => {
          resolve({ statusCode: res.statusCode });
        });
        req.on("error", () => resolve(null));
        req.setTimeout(2e3, () => {
          req.destroy();
          resolve(null);
        });
      });
      if (response && response.statusCode === 200) {
        safeLog("[Backend] Backend is ready after", attempt, "attempts");
        return true;
      }
    } catch {
    }
    safeLog(`[Backend] Waiting for backend to be ready... (${attempt}/${maxAttempts})`);
    await new Promise((resolve) => setTimeout(resolve, interval));
  }
  return false;
}
async function startBackendServer() {
  try {
    safeLog("[Backend] Starting backend server...");
    let backendScriptPath;
    if (electron.app.isPackaged) {
      backendScriptPath = path.join(process.resourcesPath, "python_backend", "main.py");
    } else {
      backendScriptPath = path.join(process.cwd(), "python_backend", "main.py");
    }
    safeLog("[Backend] Backend script:", backendScriptPath);
    backendProcess = child_process.spawn("python", [backendScriptPath, "--host", "127.0.0.1", "--port", "5000"], {
      env: {
        ...process.env,
        PYTHONUNBUFFERED: "1",
        PYTHONIOENCODING: "utf-8"
      },
      stdio: "ignore",
      windowsHide: true
    });
    backendProcess.on("error", (error) => {
      safeError("[Backend] Process error:", error.message);
      backendProcess = null;
    });
    backendProcess.on("exit", (code) => {
      safeLog("[Backend] Process exited with code:", code);
      backendProcess = null;
    });
    const isReady = await waitForBackendReady();
    if (!isReady) {
      safeError("[Backend] Backend failed to start within timeout");
      return false;
    }
    safeLog("[Backend] Backend server started successfully");
    return true;
  } catch (error) {
    safeError("[Backend] Failed to start backend server:", error);
    return false;
  }
}
function stopBackendServer() {
  if (backendProcess) {
    safeLog("[Backend] Stopping backend server...");
    backendProcess.kill();
    backendProcess = null;
    safeLog("[Backend] Backend server stopped");
  }
}
function calculateViewBounds() {
  if (!mainWindow) {
    return { x: LEFT_NAV_WIDTH, y: TOP_BAR_HEIGHT + TOOLBAR_HEIGHT, width: 800, height: 600 };
  }
  const bounds = mainWindow.getContentBounds();
  return {
    x: LEFT_NAV_WIDTH,
    y: TOP_BAR_HEIGHT + TOOLBAR_HEIGHT,
    width: bounds.width - LEFT_NAV_WIDTH,
    height: bounds.height - TOP_BAR_HEIGHT - TOOLBAR_HEIGHT
  };
}
function createView(key, url) {
  safeLog(`[BrowserView] Creating view for ${key}: ${url}`);
  const ses = electron.session.fromPartition(`persist:${key}`);
  const view = new electron.BrowserView({
    webPreferences: {
      session: ses,
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false,
      // 启用远程调试
      webSecurity: false
    }
  });
  view.webContents.loadURL(url);
  view.webContents.debugger.attach("1.3");
  safeLog(`[BrowserView] Debugger attached for ${key}`);
  view.webContents.on("page-title-updated", (_event, title) => {
    if (title.includes("登录") || title.includes("login")) {
      safeLog(`[BrowserView] Login page detected for ${key}`);
      mainWindow == null ? void 0 : mainWindow.webContents.send("python-event", {
        event: "platform:login_expired",
        data: { platform_key: key }
      });
    }
  });
  viewPool.set(key, view);
  return view;
}
function showView(key) {
  safeLog(`[BrowserView] Showing view for ${key}`);
  if (currentViewKey && currentViewKey !== key) {
    const currentView = viewPool.get(currentViewKey);
    if (currentView && mainWindow) {
      try {
        mainWindow.removeBrowserView(currentView);
      } catch (e) {
      }
    }
  }
  let view = viewPool.get(key);
  if (!view) {
    safeLog(`[BrowserView] View not found for ${key}, will be created when platform info is available`);
    return;
  }
  if (mainWindow) {
    mainWindow.addBrowserView(view);
    view.setBounds(calculateViewBounds());
    currentViewKey = key;
  }
}
function hideAllViews() {
  if (!mainWindow) return;
  viewPool.forEach((view) => {
    try {
      mainWindow.removeBrowserView(view);
    } catch (e) {
    }
  });
  currentViewKey = null;
}
function updateViewBounds() {
  const bounds = calculateViewBounds();
  viewPool.forEach((view) => {
    try {
      view.setBounds(bounds);
    } catch (e) {
    }
  });
}
function createWindow() {
  safeLog("[Main] Creating window...");
  mainWindow = new electron.BrowserWindow({
    width: 1280,
    height: 800,
    minWidth: 1024,
    minHeight: 680,
    show: false,
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      sandbox: false,
      contextIsolation: true,
      nodeIntegration: false
    }
  });
  mainWindow.on("ready-to-show", () => {
    safeLog("[Main] Window ready to show");
    mainWindow == null ? void 0 : mainWindow.show();
  });
  mainWindow.on("close", () => {
    safeLog("[Main] Window closing");
  });
  mainWindow.on("closed", () => {
    safeLog("[Main] Window closed");
    mainWindow = null;
    viewPool.forEach((view) => {
      try {
        view.webContents.close();
      } catch (e) {
      }
    });
    viewPool.clear();
  });
  mainWindow.on("resize", () => {
    updateViewBounds();
  });
  mainWindow.webContents.on("render-process-gone", (_event, details) => {
    safeError("[Main] Render process gone:", details);
  });
  mainWindow.webContents.on("did-fail-load", (_event, errorCode, errorDescription) => {
    safeError("[Main] Failed to load:", errorCode, errorDescription);
  });
  const rendererUrl = process.env["VITE_DEV_SERVER_URL"];
  if (rendererUrl) {
    safeLog("[Main] Loading URL:", rendererUrl);
    mainWindow.loadURL(rendererUrl);
  } else {
    const filePath = path.join(__dirname, "../dist/index.html");
    safeLog("[Main] Loading file:", filePath);
    mainWindow.loadFile(filePath);
  }
}
const gotTheLock = electron.app.requestSingleInstanceLock();
if (!gotTheLock) {
  safeLog("[Main] Another instance is already running, quitting...");
  electron.app.quit();
} else {
  electron.app.on("second-instance", () => {
    if (mainWindow) {
      if (mainWindow.isMinimized()) mainWindow.restore();
      mainWindow.focus();
    }
  });
}
electron.app.whenReady().then(async () => {
  safeLog("[Main] App ready");
  await startBackendServer();
  createWindow();
  electron.app.on("activate", () => {
    if (electron.BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
}).catch((error) => {
  safeError("[Main] Error on ready:", error);
});
electron.app.on("window-all-closed", () => {
  safeLog("[Main] Window all closed");
  stopBackendServer();
  if (process.platform !== "darwin") {
    electron.app.quit();
  }
});
electron.ipcMain.handle("get-app-version", () => {
  return electron.app.getVersion();
});
electron.ipcMain.handle("get-platform", () => {
  return process.platform;
});
electron.ipcMain.handle("check-backend-status", () => {
  return {
    isRunning: backendProcess !== null
  };
});
electron.ipcMain.handle("restart-backend", async () => {
  try {
    stopBackendServer();
    await new Promise((resolve) => setTimeout(resolve, 1e3));
    const success = await startBackendServer();
    return { success, message: success ? "后端服务器已重启" : "后端服务器重启失败" };
  } catch (error) {
    return { success: false, message: `重启失败: ${error.message}` };
  }
});
electron.ipcMain.handle("switch-platform", (_event, key, url) => {
  safeLog(`[IPC] Switch platform: ${key}, url: ${url}`);
  if (!viewPool.has(key) && url) {
    createView(key, url);
  }
  showView(key);
  return { success: true };
});
electron.ipcMain.handle("hide-browser-views", () => {
  safeLog("[IPC] Hide all browser views");
  hideAllViews();
  return { success: true };
});
electron.ipcMain.handle("get-current-platform", () => {
  return { key: currentViewKey };
});
function getCurrentView() {
  if (!currentViewKey) return null;
  return viewPool.get(currentViewKey) || null;
}
electron.ipcMain.handle("go-back", () => {
  const view = getCurrentView();
  if (view && view.webContents.canGoBack()) {
    view.webContents.goBack();
    return { success: true };
  }
  return { success: false };
});
electron.ipcMain.handle("go-forward", () => {
  const view = getCurrentView();
  if (view && view.webContents.canGoForward()) {
    view.webContents.goForward();
    return { success: true };
  }
  return { success: false };
});
electron.ipcMain.handle("refresh-page", () => {
  const view = getCurrentView();
  if (view) {
    view.webContents.reload();
    return { success: true };
  }
  return { success: false };
});
electron.ipcMain.handle("navigate-to", (_event, url) => {
  safeLog(`[IPC] Navigate to: ${url}`);
  const view = getCurrentView();
  if (view) {
    view.webContents.loadURL(url);
    return { success: true };
  }
  return { success: false };
});
electron.ipcMain.handle("get-navigation-state", () => {
  const view = getCurrentView();
  if (view) {
    return {
      url: view.webContents.getURL(),
      canGoBack: view.webContents.canGoBack(),
      canGoForward: view.webContents.canGoForward()
    };
  }
  return {
    url: "",
    canGoBack: false,
    canGoForward: false
  };
});
//# sourceMappingURL=main.js.map
