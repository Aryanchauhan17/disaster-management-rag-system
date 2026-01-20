function Sources({ sources }) {
    return (
        <div className="sources">
            <h3>Sources</h3>
            <ul>
                {sources.map((src, index) => (
                    <li key={index}>
                        {src.file} - page {src.page}
                    </li>
                ))}
            </ul>
        </div>
    );
}
export default Sources;