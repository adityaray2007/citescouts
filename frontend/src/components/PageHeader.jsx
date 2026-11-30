import Cloud from "./Cloud.jsx";

/** The top of every inner page: title and lede beside a small sun and cloud, echoing the home hero. */
export default function PageHeader({ title, children }) {
  return (
    <header className="masthead">
      <div>
        <h1>{title}</h1>
        {children && <p className="lede">{children}</p>}
      </div>
      <div className="mini-sky" aria-hidden="true">
        <span className="mini-sun" />
        <Cloud className="mini" />
      </div>
    </header>
  );
}
