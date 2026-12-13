// Fails if package.json, plugin.json, the SKILL.md metadata.version and the
// marketplace pin (ref v<version>) disagree. With a tag argument (v1.2.3 or
// refs/tags/v1.2.3) it also checks the tag matches. tools/release.py check
// runs the same checks plus the CHANGELOG; this one needs only Node.
'use strict';
const fs = require('node:fs');
const read = (f) => JSON.parse(fs.readFileSync(f, 'utf8'));
const entry = read('.claude-plugin/marketplace.json').plugins.find((p) => p.name === 'archsmith');
if (!entry) {
  console.error('archsmith is missing from .claude-plugin/marketplace.json');
  process.exit(1);
}
const skill = fs.readFileSync('skills/archsmith/SKILL.md', 'utf8');
const skillVersion = (skill.match(/^---\n[\s\S]*?^\s+version:\s*"?([^"\s]+)"?\s*$/m) || [])[1];
const ref = entry.source && entry.source.ref;
const versions = {
  'package.json': read('package.json').version,
  '.claude-plugin/plugin.json': read('.claude-plugin/plugin.json').version,
  'SKILL.md metadata.version': skillVersion,
  'marketplace.json ref': typeof ref === 'string' ? ref.replace(/^v/, '') : ref,
};
const tag = (process.argv[2] || '').replace(/^refs\/tags\//, '').replace(/^v/, '');
if (tag) versions['git tag'] = tag;
const unique = new Set(Object.values(versions));
if (unique.size !== 1) {
  console.error('version mismatch:', versions);
  process.exit(1);
}
console.log(`all versions are ${[...unique][0]}`);
