const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('atomicMay', {
  processTurn: (payload) => ipcRenderer.invoke('atomic-may:process-turn', payload),
  getInitialState: () => ipcRenderer.invoke('atomic-may:get-initial-state'),
  listVaultTier: (tierName) => ipcRenderer.invoke('atomic-may:list-vault-tier', tierName),
  readVaultFile: (payload) => ipcRenderer.invoke('atomic-may:read-vault-file', payload),
  verifyMerkleSeal: (blockId) => ipcRenderer.invoke('atomic-may:verify-merkle-seal', blockId),
  verifyFullLedger: () => ipcRenderer.invoke('atomic-may:verify-full-ledger'),
  ingestWikiArchive: (payload) => ipcRenderer.invoke('atomic-may:ingest-wiki-archive', payload),
  onMemoryCompiled: (callback) => {
    const listener = (_event, data) => callback(data);
    ipcRenderer.on('atomic-may:memory-compiled', listener);
    return () => ipcRenderer.removeListener('atomic-may:memory-compiled', listener);
  },
  onWikiProgress: (callback) => {
    const listener = (_event, data) => callback(data);
    ipcRenderer.on('atomic-may:wiki-progress', listener);
    return () => ipcRenderer.removeListener('atomic-may:wiki-progress', listener);
  }
});