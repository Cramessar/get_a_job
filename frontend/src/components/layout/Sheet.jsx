// One panel of paper: a title, a line on how to read it, then the content.
export default function Sheet({ title, sub, children }) {
  return (
    <section className="sx-sheet">
      <h3>{title}</h3>
      {sub && <p className="sx-sub">{sub}</p>}
      {children}
    </section>
  );
}
