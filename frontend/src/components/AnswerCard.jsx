function AnswerCard({ answer }) {
    return (
        <div className="answer-card">
            <h3>Answer</h3>
            <pre style={{ whiteSpace: "pre-wrap" }}>{answer}</pre>
        </div>
    );
}

export default AnswerCard;