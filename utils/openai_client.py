import os
import openai
import re

openai.api_key = os.getenv("OPENAI_API_KEY")

def detect_ai(text: str) -> dict:
    """Analyze text to detect AI generation"""
    try:
        system_prompt = """You are an AI text detection expert. Analyze the provided text and determine the likelihood it was AI-generated.

Consider:
- Repetitive sentence structures
- Overly formal or generic language
- Lack of personal anecdotes or opinions
- Perfect grammar/spelling (suspicious)
- Pattern consistency

Return your analysis in this exact format:
AI Probability: [0-100]%
Confidence: [low/medium/high]
Likely Model: [GPT-4/Claude/Gemini/Human/Mixed/Unknown]
Explanation: [2-3 sentence reasoning]"""

        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Analyze this text:\n\n{text[:2000]}"}
            ],
            temperature=0.3,
            max_tokens=300
        )
        
        content = response.choices[0].message.content
        
        # Parse response
        ai_prob = 50.0
        confidence = "medium"
        likely_model = "Unknown"
        explanation = "Analysis completed"
        
        for line in content.split('\n'):
            if 'AI Probability:' in line:
                try:
                    ai_prob = float(re.search(r'(\d+)', line).group(1))
                except:
                    pass
            elif 'Confidence:' in line:
                confidence = line.split(':')[1].strip().lower()
            elif 'Likely Model:' in line:
                likely_model = line.split(':')[1].strip()
            elif 'Explanation:' in line:
                explanation = line.split(':')[1].strip()
        
        return {
            "ai_probability": ai_prob,
            "confidence": confidence,
            "likely_model": likely_model,
            "explanation": explanation
        }
        
    except Exception as e:
        return {
            "ai_probability": 50.0,
            "confidence": "low",
            "likely_model": "Unknown",
            "explanation": f"Error: {str(e)}"
        }

def humanize_text(text: str, level: str = "moderate") -> dict:
    """Convert AI text to human-like text"""
    
    level_instructions = {
        "subtle": "Make minor adjustments - vary sentence structure, add minor imperfections, use more casual language.",
        "moderate": "Significantly rewrite - add personality, contractions, varied sentence lengths, occasional informalities.",
        "aggressive": "Complete rewrite - inject personal voice, opinions, anecdotes, imperfect grammar, authentic human quirks."
    }
    
    instruction = level_instructions.get(level, level_instructions["moderate"])
    
    try:
        system_prompt = f"""You are a professional editor who specializes in making AI-generated text sound authentically human.

Your task: Rewrite the text so it bypasses AI detectors while keeping the meaning intact.

Level: {instruction}

Guidelines:
- Break up overly perfect sentences
- Add contractions (I'm, don't, can't)
- Vary sentence length dramatically
- Insert occasional informalities
- Add subtle opinions or rhetorical questions
- Use more active voice
- Include minor imperfections (acceptable grammar slips)

Return ONLY the rewritten text, no explanations."""

        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Humanize this text:\n\n{text[:3000]}"}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        
        humanized = response.choices[0].message.content
        
        # Calculate simple metrics
        original_words = len(text.split())
        humanized_words = len(humanized.split())
        changes = abs(original_words - humanized_words)
        
        # Simple readability score (0-100)
        sentences = len(re.split(r'[.!?]+', humanized))
        avg_words_per_sentence = humanized_words / max(sentences, 1)
        readability = min(100, max(0, 100 - (avg_words_per_sentence - 15) * 5))
        
        return {
            "humanized_text": humanized,
            "readability_score": int(readability),
            "changes_made": changes
        }
        
    except Exception as e:
        return {
            "humanized_text": text,
            "readability_score": 50,
            "changes_made": 0
        }
