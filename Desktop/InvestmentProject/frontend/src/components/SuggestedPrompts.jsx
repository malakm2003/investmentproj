import React from 'react'
import './SuggestedPrompts.css'

const SUGGESTED_PROMPTS = [
    "Find profitable rentals in Maadi",
    "Show undervalued listings under 3M EGP",
    "Best investment properties in New Cairo",
    "High ROI apartments in Zamalek",
    "Properties for flipping in 6th October",
    "Long-term hold opportunities in Heliopolis",
]

const SuggestedPrompts = ({ onPromptClick }) => {
    return (
        <div className="suggested-prompts">
            <p className="suggested-prompts-label">Try asking:</p>
            <div className="prompts-grid">
                {SUGGESTED_PROMPTS.map((prompt, index) => (
                    <button
                        key={index}
                        className="prompt-chip"
                        onClick={() => onPromptClick(prompt)}
                    >
                        {prompt}
                    </button>
                ))}
            </div>
        </div>
    )
}

export default SuggestedPrompts

