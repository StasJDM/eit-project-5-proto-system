const { readFileSync } = require("node:fs");
const { join } = require("node:path");

const csvPath = join(__dirname, "program", "app", "resources", "test_1.csv");
const channelCount = 208;
const lines = readFileSync(csvPath, "utf8").split(/\r?\n/);
const t = new Map();

for (const [index, line] of lines.entries()) {
  if (!line.trim()) {
    continue;
  }

  // The first 208 columns contain the measurement channels.
  const channels = line.split(";").slice(0, channelCount);
  if (channels.length !== channelCount) {
    throw new Error(`Line ${index + 1}: expected ${channelCount} measurement channels`);
  }

  const values = channels.map((channel, column) => {
    const text = channel.trim();
    const number = Number(text.replace(",", "."));
    if (!text || !Number.isFinite(number)) {
      throw new Error(`Line ${index + 1}, column ${column + 1}: invalid measurement`);
    }
    return number;
  });

  if (values.some((value) => value !== 0)) {
    t.set(String(t.size), { 0: values });
  }
}

t.set("param", "1_1_400_5.000000");
console.dir([...t.keys()], { maxArrayLength: null });
