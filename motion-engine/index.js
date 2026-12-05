// Motion Studio Engine (Bang Motion Architecture, MIT)
// First-class Motion Graphics Engine for AI Video Studio
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { exportVideo, exportSnapshots, OUTPUT_PATHS, resolveSafeOutputPath } from './export/exporter.js';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const TEMPLATES_DIR = path.join(__dirname, 'templates');
const PRESETS_FILE = path.join(__dirname, 'styles/presets.json');

/**
 * Returns catalog of all available motion graphic templates.
 */
export function listTemplates() {
  if (!fs.existsSync(TEMPLATES_DIR)) return [];
  const entries = fs.readdirSync(TEMPLATES_DIR, { withFileTypes: true });
  const templates = [];

  for (const entry of entries) {
    if (entry.isDirectory()) {
      const schemaPath = path.join(TEMPLATES_DIR, entry.name, 'schema.json');
      if (fs.existsSync(schemaPath)) {
        try {
          const schema = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
          templates.push(schema);
        } catch (err) {
          console.error(`Error loading schema for template ${entry.name}:`, err.message);
        }
      }
    }
  }

  return templates;
}

/**
 * Retrieves a template by its ID or directory name.
 */
export function getTemplate(templateId) {
  const templates = listTemplates();
  let match = templates.find(t => t.id === templateId || t.category === templateId);

  // Also match by folder name
  if (!match) {
    const candidateDir = path.join(TEMPLATES_DIR, templateId);
    const schemaPath = path.join(candidateDir, 'schema.json');
    if (fs.existsSync(schemaPath)) {
      match = JSON.parse(fs.readFileSync(schemaPath, 'utf8'));
    }
  }

  if (!match) {
    throw new Error(`Template not found: ${templateId}`);
  }

  const folderName = match.category || templateId;
  const htmlPath = path.join(TEMPLATES_DIR, folderName, 'template.html');
  const templateHtml = fs.existsSync(htmlPath) ? fs.readFileSync(htmlPath, 'utf8') : '';

  return { schema: match, templateHtml, folderPath: path.join(TEMPLATES_DIR, folderName) };
}

/**
 * Returns design presets (10 style directions, 19 opener concepts, 6 explainer styles).
 */
export function getPresets() {
  if (!fs.existsSync(PRESETS_FILE)) return {};
  return JSON.parse(fs.readFileSync(PRESETS_FILE, 'utf8'));
}

/**
 * Recursively resolves nested template tokens like {{colors.accent}}.
 */
function getNestedValue(obj, keyPath) {
  const parts = keyPath.split('.');
  let current = obj;
  for (const p of parts) {
    if (current === undefined || current === null) return undefined;
    current = current[p];
  }
  return current;
}

/**
 * Interpolates template variables with parameter values.
 */
export function renderTemplateHtml(templateHtml, parameters = {}) {
  return templateHtml.replace(/\{\{([\w\.]+)\}\}/g, (match, token) => {
    const val = getNestedValue(parameters, token);
    return val !== undefined ? String(val) : match;
  });
}

/**
 * Creates a standalone motion project from a template.
 */
export function createMotionProject({
  projectName,
  templateId = 'opener',
  parameters = {},
  targetDir = null
}) {
  const { schema, templateHtml } = getTemplate(templateId);

  // Merge default parameters from schema
  const mergedParams = {};
  if (schema.parameters) {
    for (const [key, prop] of Object.entries(schema.parameters)) {
      if (prop.default !== undefined) mergedParams[key] = prop.default;
      else if (typeof prop === 'object') {
        mergedParams[key] = {};
        for (const [subKey, subProp] of Object.entries(prop)) {
          if (subProp.default !== undefined) mergedParams[key][subKey] = subProp.default;
        }
      }
    }
  }

  // Deep override with user parameters
  for (const [key, val] of Object.entries(parameters)) {
    if (typeof val === 'object' && val !== null && !Array.isArray(val)) {
      mergedParams[key] = Object.assign({}, mergedParams[key] || {}, val);
    } else {
      mergedParams[key] = val;
    }
  }

  const renderedHtml = renderTemplateHtml(templateHtml, mergedParams);

  // Default project location: projects/<projectName>
  const projectFolder = targetDir
    ? path.resolve(targetDir, projectName)
    : path.resolve(__dirname, '../projects', projectName);

  fs.mkdirSync(projectFolder, { recursive: true });

  // Write index.html
  const indexPath = path.join(projectFolder, 'index.html');
  fs.writeFileSync(indexPath, renderedHtml, 'utf8');

  // Write project.json config
  const projectConfig = {
    projectName,
    templateId: schema.id,
    category: schema.category,
    created: new Date().toISOString(),
    parameters: mergedParams,
    schema
  };
  fs.writeFileSync(path.join(projectFolder, 'project.json'), JSON.stringify(projectConfig, null, 2), 'utf8');

  return {
    projectFolder,
    indexPath,
    config: projectConfig
  };
}

export {
  exportVideo,
  exportSnapshots,
  OUTPUT_PATHS,
  resolveSafeOutputPath
};
