function QueryBox({ question, setQuestion, onAsk }) {
    return (
        <div className="query-box">
            <textarea
              rows="4"
              placeholder="Ask a disaster-related question....."
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              />

              <button onClick={onAsk}>Ask</button>
        </div>
    );
}

export default QueryBox;