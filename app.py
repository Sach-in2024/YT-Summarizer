import streamlit as st
import requests
import yt_dlp
from ollama import chat  # Correct import for latest SDK

# Prompt template
PROMPT = """You are a YouTube video summarizer. You will summarize the transcript text
and provide the important summary in points, within 250 words. 
Please provide the summary of the text given here: """

# Function to extract transcript using yt-dlp
def extract_transcript_yt_dlp(youtube_url):
    try:
        ydl_opts = {
            'skip_download': True,
            'writesubtitles': True,
            'subtitleslangs': ['en'],
            'quiet': True,
            'writeautomaticsub': True,
            'subtitlesformat': 'vtt'
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info_dict = ydl.extract_info(youtube_url, download=False)
            subtitles = info_dict.get('subtitles') or info_dict.get('automatic_captions')
            if not subtitles or 'en' not in subtitles:
                st.error("No English subtitles found for this video.")
                return None

            # Get the URL of the English subtitles
            sub_url = subtitles['en'][0]['url']
            res = requests.get(sub_url)

            # Parse VTT and remove timestamps
            lines = [
                line.strip() for line in res.text.splitlines()
                if line.strip() and not line[0].isdigit() and '-->' not in line
            ]
            transcript = " ".join(lines)
            return transcript

    except Exception as e:
        st.error(f"Error extracting transcript via yt-dlp: {e}")
        return None

# Function to generate summary via Ollama
def generate_ollama_summary(transcript_text, prompt):
    try:
        response = chat(
            model="llama2-7b-chat-int8",  # Replace with any local Ollama model you installed
            messages=[{"role": "user", "content": prompt + transcript_text}]
        )
        return response['content']
    except Exception as e:
        st.error(f"Error generating summary from Ollama: {e}")
        return None

# Streamlit UI
st.title("YouTube Transcript to Detailed Notes Converter (Ollama + yt-dlp)")

youtube_link = st.text_input("Enter YouTube Video Link:")

if youtube_link:
    try:
        video_id = youtube_link.split("v=")[1].split("&")[0]
        st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", use_column_width=True)
    except Exception:
        st.warning("Invalid YouTube link format.")

if st.button("Get Detailed Notes") and youtube_link:
    transcript_text = extract_transcript_yt_dlp(youtube_link)
    if transcript_text:
        summary = generate_ollama_summary(transcript_text, PROMPT)
        if summary:
            st.markdown("## Detailed Notes:")
            st.write(summary)
