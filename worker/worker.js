// The chef of a small restaurant: answers which dishes contain nuts.
// Usage: GET /?dish=1

const DISHES = new Map([
  ["1", { name: "שקשוקה", nuts: false, answer: "בשקשוקה שלי אין אגוזים, רק עגבניות, פלפלים וביצים." }],
  ["2", { name: "סלט סלק", nuts: true, answer: "שימו לב, בסלט הסלק שלי יש אגוזי מלך." }],
  ["3", { name: "בקלאווה", nuts: true, answer: "שימו לב, הבקלאווה שלי מלאה בפיסטוקים ובאגוזי מלך." }],
]);

const HEADERS = {
  "Content-Type": "application/json; charset=utf-8",
  "Access-Control-Allow-Origin": "*",
};

function json(data, status = 200) {
  return new Response(JSON.stringify(data), { status, headers: HEADERS });
}

export default {
  async fetch(request) {
    const id = new URL(request.url).searchParams.get("dish");
    const dish = DISHES.get(id);

    if (!dish) {
      return json({ error: "המנה לא נמצאה. אפשר לבחור מנה 1, 2 או 3." }, 404);
    }
    return json({ dish: dish.name, nuts: dish.nuts, answer: dish.answer });
  },
};
