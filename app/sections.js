// The sections a grade-5 class covers: the clusters of the grade 5 standards, under
// their domains. Whoever adds a grade-5 child ticks the ones the class has covered,
// and new questions come only from those. Only grade 5 has sections for now.
//
// Cluster headings from the Learning Commons Knowledge Graph (CC BY 4.0), California
// Mathematics standards provided by the California Department of Education.
export const GRADE5_SECTIONS = [
  ["Operations and Algebraic Thinking", [
    ["5.OA.A", "Write and interpret numerical expressions"],
    ["5.OA.B", "Analyze patterns and relationships"]]],
  ["Number and Operations in Base Ten", [
    ["5.NBT.A", "Understand the place value system"],
    ["5.NBT.B", "Perform operations with multi-digit whole numbers and with decimals to hundredths"]]],
  ["Number and Operations: Fractions", [
    ["5.NF.A", "Use equivalent fractions as a strategy to add and subtract fractions"],
    ["5.NF.B", "Multiply and divide fractions, extending what they know about multiplying and dividing"]]],
  ["Measurement and Data", [
    ["5.MD.A", "Convert like measurement units within a given measurement system"],
    ["5.MD.B", "Represent and interpret data"],
    ["5.MD.C", "Volume, and how it relates to multiplication and addition"]]],
  ["Geometry", [
    ["5.G.A", "Graph points on the coordinate plane to solve problems"],
    ["5.G.B", "Classify two-dimensional figures by their properties"]]],
];

const ALL = GRADE5_SECTIONS.flatMap(([, list]) => list.map(([code]) => code));

// The sections a level can choose from, or null for a level without them.
export const sectionsFor = (level) => (level === "5" ? GRADE5_SECTIONS : null);

// What to store from the ticked codes: null when every section is ticked (no limit).
export function coveredToStore(level, ticked) {
  if (!sectionsFor(level)) return null;
  if (!ticked.length) throw new Error("Tick at least one section the class has covered.");
  return ALL.every((c) => ticked.includes(c)) ? null : ALL.filter((c) => ticked.includes(c));
}

// "7 of 11 sections covered", or "" when there is no limit.
export function coveredSummary(level, covered) {
  if (!sectionsFor(level) || !covered) return "";
  return `${covered.length} of ${ALL.length} sections covered`;
}
