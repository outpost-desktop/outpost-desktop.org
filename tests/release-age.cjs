const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const context = {document:{querySelector:()=>null,querySelectorAll:()=>[]}};
vm.createContext(context);
vm.runInContext(fs.readFileSync('site/site.js','utf8'),context);
const now=Date.parse('2027-01-01T00:00:00Z');
for(const [minutes,expected] of [[0,'just now'],[1,'1 minute ago'],[59,'59 minutes ago'],[60,'1 hour ago'],[1439,'23 hours ago'],[1440,'1 day ago'],[10079,'6 days ago'],[10080,'1 week ago'],[20160,'2 weeks ago']]) {
 assert.equal(context.releaseAge(new Date(now-minutes*60000).toISOString(),now),expected);
}
assert.equal(context.releaseAge('invalid',now),null);
assert.equal(context.releaseAge(new Date(now+120000).toISOString(),now),null);
console.log('PASS: elapsed-time boundaries and invalid/future dates.');
