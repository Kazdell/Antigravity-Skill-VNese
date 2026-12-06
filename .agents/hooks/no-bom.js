#!/usr/bin/env node
/**
 * Workspace PostToolUse Hook (UTF-8 No-BOM Guard):
 * Strips leading UTF-8 BOM (0xEF 0xBB 0xBF) from written/edited text files and
 * from git-dirty / `.agents/` text files modified by shell commands (e.g., PowerShell 5.1 Set-Content).
 * Always emits `{}` so tool output is never clobbered.
 */
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');

const MAX_FILE_BYTES = 5 * 1024 * 1024;
const SAMPLE_BYTES = 4096;
const BINARY_EXTS = new Set([
  '.exe', '.dll', '.so', '.dylib', '.lib', '.obj', '.o', '.a', '.bin', '.dat',
  '.png', '.jpg', '.jpeg', '.gif', '.webp', '.ico', '.bmp', '.tif', '.tiff',
  '.pdf', '.zip', '.gz', '.bz2', '.xz', '.7z', '.tar', '.rar',
  '.woff', '.woff2', '.ttf', '.otf', '.eot',
  '.mp3', '.mp4', '.wav', '.ogg', '.webm', '.avi', '.mov',
  '.pyc', '.pyo', '.class', '.jar', '.war', '.db', '.sqlite', '.sqlite3',
  '.xlsx', '.xls', '.docx', '.doc', '.pptx', '.ppt', '.pdb', '.wasm',
  // Windows PowerShell 5.1 needs UTF-8 BOM when scripts contain non-ASCII text
  '.ps1', '.psm1', '.psd1'
]);
const SKIP_DIRS = new Set(['.git', 'node_modules', '__pycache__', '.venv', 'venv', 'target', 'dist', 'build']);

let rawInput = '';
process.stdin.setEncoding('utf8');
process.stdin.on('data', (chunk) => {
  rawInput += chunk;
});

function isBinaryExt(filePath) {
  return BINARY_EXTS.has(path.extname(filePath).toLowerCase());
}

function stripBomIfPresent(filePath) {
  if (!filePath || isBinaryExt(filePath)) return false;
  let stat;
  try {
    stat = fs.lstatSync(filePath);
  } catch {
    return false;
  }
  if (!stat.isFile() || stat.size < 3 || stat.size > MAX_FILE_BYTES) return false;

  const toRead = Math.min(stat.size, SAMPLE_BYTES);
  const sample = Buffer.allocUnsafe(toRead);
  let fd;
  try {
    fd = fs.openSync(filePath, 'r');
    const bytesRead = fs.readSync(fd, sample, 0, toRead, 0);
    if (bytesRead < 3) return false;
    if (sample[0] !== 0xEF || sample[1] !== 0xBB || sample[2] !== 0xBF) return false;
    if (sample.subarray(3, bytesRead).includes(0x00)) return false;
  } catch {
    return false;
  } finally {
    if (fd !== undefined) {
      try { fs.closeSync(fd); } catch {}
    }
  }

  try {
    const full = fs.readFileSync(filePath);
    if (full.length >= 3 && full[0] === 0xEF && full[1] === 0xBB && full[2] === 0xBF) {
      fs.writeFileSync(filePath, full.subarray(3));
      return true;
    }
  } catch {}
  return false;
}

function walkAgentsDir(dir, depth, out) {
  if (depth > 4) return;
  let entries;
  try {
    entries = fs.readdirSync(dir, { withFileTypes: true });
  } catch {
    return;
  }
  for (const entry of entries) {
    if (SKIP_DIRS.has(entry.name)) continue;
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkAgentsDir(fullPath, depth + 1, out);
    } else if (entry.isFile()) {
      out.push(fullPath);
    }
  }
}

function checkGitDirtyFiles(cwd) {
  try {
    const out = execFileSync('git', ['status', '--porcelain=v1', '-z'], {
      cwd,
      timeout: 1000,
      maxBuffer: 1024 * 1024,
      stdio: ['ignore', 'pipe', 'ignore']
    });
    const tokens = out.toString('utf8').split('\0');
    for (let i = 0; i < tokens.length; i++) {
      const rec = tokens[i];
      if (rec.length < 4) continue;
      const xy = rec.slice(0, 2);
      if (xy.includes('D')) continue;
      let relPath = rec.slice(3);
      if (xy[0] === 'R' || xy[0] === 'C') {
        i++; // skip rename/copy source path
      }
      if (!relPath || relPath.endsWith('/')) continue;
      stripBomIfPresent(path.resolve(cwd, relPath));
    }
    return true;
  } catch {
    return false;
  }
}

function checkKnownAgentsFiles(cwd) {
  const stateDir = path.join(cwd, '.agents', 'state');
  for (const name of ['tool-index.md', 'tool-index.json']) {
    stripBomIfPresent(path.join(cwd, '.agents', name));
    stripBomIfPresent(path.join(stateDir, name));
  }
  for (const name of ['hooks.json', 'SKILL_INDEX.md']) {
    stripBomIfPresent(path.join(cwd, '.agents', name));
  }
}

process.stdin.on('end', () => {
  try {
    const payload = JSON.parse(rawInput || '{}');
    const toolName = (payload.toolCall && payload.toolCall.name) || '';
    const args = (payload.toolCall && payload.toolCall.args) || {};

    if (toolName === 'write_file' || toolName === 'edit_file') {
      const targetPath = args.Path || args.path || '';
      if (targetPath) {
        stripBomIfPresent(path.resolve(targetPath));
      }
    } else if (toolName === 'run_command') {
      const cwd = payload.cwd || (Array.isArray(payload.workspacePaths) && payload.workspacePaths[0]) || process.cwd();
      const inGitRepo = checkGitDirtyFiles(cwd);
      checkKnownAgentsFiles(cwd);
      if (!inGitRepo) {
        const agentsDir = path.join(cwd, '.agents');
        if (fs.existsSync(agentsDir)) {
          const files = [];
          walkAgentsDir(agentsDir, 0, files);
          for (const f of files) stripBomIfPresent(f);
        }
      }
    }
  } catch {}
  process.stdout.write('{}');
});
