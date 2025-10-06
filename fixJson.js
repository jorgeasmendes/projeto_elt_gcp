function fixJson(docJson) {
  if (docJson == null) {
    return null;
  }
  try {
    var cleaned = docJson.replace(/\bNaN\b/g, 'null');
    return JSON.stringify(JSON.parse(cleaned));
  } catch (e) {
    return null;
  }
}
