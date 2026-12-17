import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import Photo from "../components/Photo.jsx";
import useProperties from "../utils/useProperties.js";
import { matchProperties } from "../services/propertyService.js";
import { parseRequest } from "../utils/parseRequest.js";
import { BUSINESS_TYPES, districtName, formatArea, formatPrice, uniqueDistricts } from "../utils/format.js";

const EXAMPLES = [
  "Кофейня в центре до 60 000 сом",
  "Офис на 15 сотрудников",
  "Помещение с вытяжкой и парковкой под ресторан",
  "Аптека до 50 000, первая линия",
];

const GREETING = {
  role: "bot",
  text: "Здравствуйте! Опишите бизнес, бюджет и требования — например, «кофейня до 60 000 сом, нужна вытяжка». Я подберу помещения и объясню, почему они подходят.",
};

function ResultCard({ r }) {
  return (
    <div className="ai-result">
      <div className="pcard ai-card">
        <div className="pcard-photo"><Photo src={r.photo} alt={r.title} /></div>
        <h3 className="pcard-title">{r.title}</h3>
        <div className="pcard-sub">{[districtName(r.district), formatArea(r.area_m2)].filter(Boolean).join(" · ")}</div>
        <div className="pcard-price">{formatPrice(r.price_kgs)}</div>
      </div>
      <div className="ai-why">
        <div className={`match-badge ${r.match_score >= 80 ? "hi" : r.match_score >= 60 ? "mid" : "lo"}`}>
          Совпадение {r.match_score}%
        </div>
        <h3>Почему подходит</h3>
        <ul className="why-list">{(r.reasons || []).map((t, i) => <li key={i}>{t}</li>)}</ul>
        {r.warnings?.length > 0 && <ul className="warn-list">{r.warnings.map((t, i) => <li key={i}>{t}</li>)}</ul>}
        <Link to={`/property/${r.listing_id}`} className="btn btn-lime">Открыть объект</Link>
      </div>
    </div>
  );
}

export default function Assistant() {
  const { data } = useProperties();
  const districts = uniqueDistricts(data);
  const [messages, setMessages] = useState([GREETING]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [pending, setPending] = useState(null); // text of a request waiting for a business type
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages]);

  const push = (...m) => setMessages((prev) => [...prev, ...m]);

  const run = async (req, summary) => {
    setBusy(true);
    try {
      const res = await matchProperties(req);
      const results = res.results || [];
      push(
        results.length
          ? { role: "bot", text: `Понял запрос: ${summary}. Вот лучшие варианты:`, results: results.slice(0, 3) }
          : { role: "bot", text: `Понял запрос: ${summary}. Подходящих помещений не нашлось — попробуйте увеличить бюджет или убрать часть требований.` }
      );
    } catch {
      push({ role: "bot", text: "Сервис подбора сейчас недоступен. Нужны запущенные бэкенд и AI-сервис.", error: true });
    } finally {
      setBusy(false);
    }
  };

  // A clarification is appended to the original request and the whole text is parsed again
  const handle = (fullText) => {
    const { req, summary, needsBusiness } = parseRequest(fullText, districts);
    if (needsBusiness) {
      setPending(fullText);
      push({ role: "bot", text: "Уточните, для какого бизнеса нужно помещение:", choices: Object.entries(BUSINESS_TYPES) });
      return;
    }
    setPending(null);
    run(req, summary);
  };

  const send = (text) => {
    const value = text.trim();
    if (!value || busy) return;
    setInput("");
    push({ role: "user", text: value });
    handle(pending ? `${pending} ${value}` : value);
  };

  const choose = (key) => {
    if (!pending || busy) return;
    push({ role: "user", text: BUSINESS_TYPES[key] });
    handle(`${pending} ${BUSINESS_TYPES[key]}`);
  };

  const reset = () => {
    setMessages([GREETING]);
    setPending(null);
    setInput("");
  };

  return (
    <div className="container page">
      <h1 className="page-title">Ваш ИИ-помощник SafeJ</h1>
      <p className="section-sub">Опишите бизнес, бюджет и требования — получите персональный подбор.</p>

      <div className="assistant">
        <aside className="assistant-side">
          <button className="btn btn-lime" onClick={reset}>Новый диалог</button>
          <h3>Попробуйте спросить</h3>
          {EXAMPLES.map((e) => (
            <button key={e} className="example" onClick={() => send(e)} disabled={busy}>{e}</button>
          ))}
        </aside>

        <section className="chat">
          <div className="chat-head">SafeJ.AI <span>· подбор по реальным объявлениям</span></div>
          <div className="chat-body">
            {messages.map((m, i) => (
              <div key={i} className={`msg msg-${m.role}`}>
                <div className={`bubble ${m.error ? "bubble-error" : ""}`}>{m.text}</div>
                {m.choices && pending && i === messages.length - 1 && (
                  <div className="choices">
                    {m.choices.map(([k, v]) => <button key={k} className="choice" onClick={() => choose(k)}>{v}</button>)}
                  </div>
                )}
                {m.results?.map((r) => <ResultCard key={r.listing_id} r={r} />)}
              </div>
            ))}
            {busy && <div className="msg msg-bot"><div className="bubble typing">Подбираю помещения…</div></div>}
            <div ref={endRef} />
          </div>
          <form className="chat-input" onSubmit={(e) => { e.preventDefault(); send(input); }}>
            <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Напишите ваш запрос…" maxLength={300} aria-label="Запрос" />
            <button className="btn btn-lime" type="submit" disabled={busy || !input.trim()}>Отправить</button>
          </form>
          <p className="note">ИИ помогает сравнивать варианты, но не гарантирует доходность или безопасность сделки.</p>
        </section>
      </div>
    </div>
  );
}
