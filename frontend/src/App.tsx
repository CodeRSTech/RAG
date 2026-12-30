import { useEffect, useState, type FormEvent } from "react";

/** Product returned by the API; null means that an optional value is unknown. */
export type Product = {
  id: string;
  name: string;
  description: string;
  category: string | null;
  price: string | null;
  average_rating?: string | null;
  rating_number?: number | null;
};
/** Catalog metadata and mapped field names used to enable available filters. */
export type Catalog = {
  label: string;
  count: number;
  fields: string[];
  mode: "extractive" | "azure" | "ollama" | "gemini";
  database_available: boolean;
};
/** Answer text, generation mode, and the source products returned by search. */
export type Answer = { answer: string; mode: string; sources: Product[] };
/** Tool-calling answer, provider label, and database records used as evidence. */
export type RAGAnswer = { answer: string; provider: "local" | "azure" | "gemini"; sources: Product[] };
/** Filtered products and the total before the backend's 50-item limit. */
export type ProductList = { products: Product[]; total: number };
/** Bounded PostgreSQL search results and their full matching count. */
export type DatabaseProductList = { products: Product[]; total: number };
/** Aggregate facts returned without loading catalog records into the UI. */
export type CatalogStats = {
  product_count: number;
  average_rating: string | null;
  top_categories: { category: string; product_count: number }[];
};

/**
 * Fetch a JSON API response and surface HTTP errors as readable messages.
 *
 * `T` is a compile-time expectation, not runtime response validation. Non-string
 * error details fall back to the HTTP status; network and JSON errors propagate.
 */
export async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null);
    const detail = typeof body === "object" && body !== null && "detail" in body ? body.detail : null;
    throw new Error(typeof detail === "string" ? detail : `Request failed (${response.status}). Check the backend.`);
  }
  return response.json() as Promise<T>;
}

/** Render source or filter-result cards, omitting unknown optional values. */
export function ProductCards({ products }: { products: Product[] }) {
  if (!products.length) return <p className="text-sm text-slate-400">No products found.</p>;
  return <ul className="space-y-3">{products.map((product) => (
    <li key={product.id} className="rounded-lg border border-slate-700 bg-slate-900 p-4">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <strong>{product.name}</strong><span className="text-xs text-cyan-300">[{product.id}]</span>
      </div>
      <p className="mt-1 text-sm text-slate-300">{product.description}</p>
      <p className="mt-2 text-xs text-slate-400">
        {[product.category, product.price !== null ? `Price: ${product.price}` : null].filter(Boolean).join(" · ")}
      </p>
    </li>
  ))}</ul>;
}

/**
 * Render the catalog search and filter UI.
 *
 * Catalog metadata controls which filters are enabled. Search results and
 * filter results are independent; both forms share the busy and error state.
 */
export default function App() {
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [products, setProducts] = useState<ProductList | null>(null);
  const [ragQuestion, setRagQuestion] = useState("");
  const [ragAnswer, setRagAnswer] = useState<RAGAnswer | null>(null);
  const [dbQuery, setDbQuery] = useState("");
  const [dbResults, setDbResults] = useState<DatabaseProductList | null>(null);
  const [dbStats, setDbStats] = useState<CatalogStats | null>(null);
  const [category, setCategory] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    // Load metadata once so the UI can display the catalog and available fields.
    request<Catalog>("/api/catalog").then(setCatalog).catch((err: Error) => setError(err.message));
  }, []);

  async function ask(event: FormEvent) {
    // Search is always performed by the backend before any optional generation.
    event.preventDefault();
    setBusy(true); setError(""); setAnswer(null);
    try {
      setAnswer(await request<Answer>("/api/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      }));
    } catch (err) { setError(err instanceof Error ? err.message : "Could not ask the question."); }
    finally { setBusy(false); }
  }

  async function filter(event: FormEvent) {
    // Omit empty fields so the backend only applies explicitly requested filters.
    event.preventDefault();
    setBusy(true); setError(""); setProducts(null);
    const params = new URLSearchParams();
    if (category.trim()) params.set("category", category.trim());
    if (maxPrice.trim()) params.set("max_price", maxPrice.trim());
    try { setProducts(await request<ProductList>(`/api/products?${params}`)); }
    catch (err) { setError(err instanceof Error ? err.message : "Could not filter products."); }
    finally { setBusy(false); }
  }

  async function askWithTools(event: FormEvent) {
    event.preventDefault();
    setBusy(true); setError(""); setRagAnswer(null);
    try {
      setRagAnswer(await request<RAGAnswer>("/api/rag/ask", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: ragQuestion }),
      }));
    } catch (err) { setError(err instanceof Error ? err.message : "Could not ask the tool-calling endpoint."); }
    finally { setBusy(false); }
  }

  async function searchDatabase(event: FormEvent) {
    event.preventDefault();
    setBusy(true); setError(""); setDbResults(null);
    const params = new URLSearchParams();
    if (dbQuery.trim()) params.set("query", dbQuery.trim());
    try { setDbResults(await request<DatabaseProductList>(`/api/db/products?${params}`)); }
    catch (err) { setError(err instanceof Error ? err.message : "Could not search PostgreSQL."); }
    finally { setBusy(false); }
  }

  async function loadDatabaseStats() {
    setBusy(true); setError(""); setDbStats(null);
    try { setDbStats(await request<CatalogStats>("/api/db/stats")); }
    catch (err) { setError(err instanceof Error ? err.message : "Could not load PostgreSQL statistics."); }
    finally { setBusy(false); }
  }

  return (
    <main className="mx-auto max-w-6xl px-5 py-10">
      <p className="text-sm font-bold uppercase tracking-widest text-cyan-300">Local-first learning project</p>
      <h1 className="mt-3 text-4xl font-bold">Explore a product catalog</h1>
      <p className="mt-3 max-w-3xl text-slate-300">Compare explicit text retrieval with exact product filters. Inspect the sources instead of assuming an answer is correct.</p>
      <div className="mt-5 rounded-lg border border-slate-700 bg-slate-900 p-4 text-sm">
        {catalog ? <><strong>{catalog.label}</strong> · {catalog.count} products · {catalog.mode === "extractive"
          ? "Extractive mode: no LLM is generating answers"
          : `${catalog.mode === "azure" ? "Azure" : catalog.mode === "gemini" ? "Google Gemini" : "Ollama"} generation enabled`}{catalog.count === 0 && <p className="mt-2">Catalog is empty. Run the bounded JSONL loader, then reload this page.</p>}</> : error ? "Backend unavailable." : "Connecting to backend..."}
      </div>
      {error && <p role="alert" className="mt-4 rounded-lg border border-red-500 bg-red-950 p-4 text-red-100">{error}</p>}
      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-700 bg-slate-900/50 p-5">
          <h2 className="text-xl font-semibold">Ask about products</h2>
          <p className="mt-2 text-sm text-slate-400">The app searches product text first. In extractive mode it shows matching excerpts; Gemini, Azure, or Ollama can optionally generate an answer.</p>
          <form onSubmit={ask} className="mt-4 space-y-3">
            <label htmlFor="question" className="block text-sm">Your question</label>
            <input id="question" className="w-full" value={question} onChange={(e) => setQuestion(e.target.value)} maxLength={500} required placeholder="Which products help organize my desk?" />
            <button disabled={busy || !catalog} className="bg-cyan-300 text-slate-950">Search and answer</button>
          </form>
          <p className="mt-4 text-xs text-slate-400">Try words from the products in your imported slice.</p>
          {answer && <div className="mt-6 space-y-4">
            <div><h3 className="font-semibold">Answer <span className="text-xs font-normal text-slate-400">({answer.mode})</span></h3>
              <p className="mt-2 whitespace-pre-wrap text-sm text-slate-200">{answer.answer}</p></div>
            <div><h3 className="mb-2 font-semibold">Retrieved sources</h3><ProductCards products={answer.sources} /></div>
          </div>}
        </section>
        <section className="rounded-xl border border-slate-700 bg-slate-900/50 p-5">
          <h2 className="text-xl font-semibold">Filter products</h2>
          <p className="mt-2 text-sm text-slate-400">These are deterministic filters, not an LLM tool call. Results with unknown values are excluded from that filter.</p>
          <form onSubmit={filter} className="mt-4 space-y-3">
            <label className="block text-sm">Exact category<input className="mt-1 block w-full" value={category} onChange={(e) => setCategory(e.target.value)} disabled={!catalog?.fields.includes("category")} /></label>
            <label className="block text-sm">Maximum price<input className="mt-1 block w-full" type="number" min="0" step="any" value={maxPrice} onChange={(e) => setMaxPrice(e.target.value)} disabled={!catalog?.fields.includes("price")} placeholder="e.g. 25" /></label>
            <button disabled={busy || !catalog} className="bg-slate-200 text-slate-950">Apply filters</button>
          </form>
          {products && <div className="mt-6"><h3 className="mb-2 font-semibold">Results ({products.total}{products.total > 50 ? ", showing first 50" : ""})</h3><ProductCards products={products.products} /></div>}
        </section>
      </div>
      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <section className="rounded-xl border border-slate-700 bg-slate-900/50 p-5">
          <h2 className="text-xl font-semibold">Ask with catalog tools</h2>
          <p className="mt-2 text-sm text-slate-400">Gemini or Azure mode may call bounded catalog search, product detail, or statistics tools (up to three tool calls). Other modes use a deterministic local path without an LLM.</p>
          <form onSubmit={askWithTools} className="mt-4 space-y-3">
            <label htmlFor="rag-question" className="block text-sm">Your tool-calling question</label>
            <input id="rag-question" className="w-full" value={ragQuestion} onChange={(e) => setRagQuestion(e.target.value)} maxLength={500} required placeholder="How many products are in the catalog?" />
            <button disabled={busy || !catalog} className="bg-cyan-300 text-slate-950">Ask with tools</button>
          </form>
          {ragAnswer && <div className="mt-6 space-y-4">
            <p className="whitespace-pre-wrap text-sm text-slate-200"><strong>Answer ({ragAnswer.provider}):</strong>{"\n"}{ragAnswer.answer}</p>
            <div><h3 className="mb-2 font-semibold">Evidence returned by tools</h3><ProductCards products={ragAnswer.sources} /></div>
          </div>}
        </section>
        <section className="rounded-xl border border-slate-700 bg-slate-900/50 p-5">
          <h2 className="text-xl font-semibold">Query PostgreSQL</h2>
          <p className="mt-2 text-sm text-slate-400">Search and statistics use the same PostgreSQL catalog as the other forms.</p>
          <form onSubmit={searchDatabase} className="mt-4 space-y-3">
            <label htmlFor="db-query" className="block text-sm">Search words (optional)</label>
            <input id="db-query" className="w-full" value={dbQuery} onChange={(e) => setDbQuery(e.target.value)} maxLength={200} disabled={!catalog?.database_available} placeholder="e.g. cordless drill" />
            <button disabled={busy || !catalog?.database_available} className="bg-slate-200 text-slate-950">Search database</button>
          </form>
          <button type="button" onClick={loadDatabaseStats} disabled={busy || !catalog?.database_available} className="mt-3 bg-slate-200 text-slate-950">Load database statistics</button>
          {dbResults && <div className="mt-5 space-y-2"><h3 className="font-semibold">Matches ({dbResults.total})</h3><ProductCards products={dbResults.products} /></div>}
          {dbStats && <div className="mt-5 text-sm"><h3 className="font-semibold">Database totals</h3>
            <p>{dbStats.product_count} products · average rating {dbStats.average_rating ?? "unknown"}</p>
            <p className="mt-1 text-slate-400">Top categories: {dbStats.top_categories.map((item) => `${item.category} (${item.product_count})`).join(", ") || "none"}</p>
          </div>}
        </section>
      </div>
    </main>
  );
}
