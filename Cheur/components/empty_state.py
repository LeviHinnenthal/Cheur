"""
Phase 4.4: Empty States & Skeleton Loaders
Components for displaying empty states and loading placeholders
"""

import streamlit as st
from typing import Optional

class EmptyState:
    """Phase 4.4: Empty state components for better UX."""

    @staticmethod
    def show(
        heading: str = "No data available",
        message: str = "Get started by adding some content",
        icon: str = "📭",
        cta_text: Optional[str] = None,
        cta_callback: Optional[callable] = None
    ):
        """
        Display an empty state message.

        Args:
            heading: Main heading text
            message: Descriptive message
            icon: Emoji or icon to display
            cta_text: Call-to-action button text (optional)
            cta_callback: Function to call when CTA is clicked
        """

        empty_state_html = f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

            .empty-state-container {{
                display: flex;
                flex-direction: column;
                align-items: center;
                justify-content: center;
                padding: 80px 20px;
                text-align: center;
                font-family: 'Inter', sans-serif;
            }}

            .empty-state-icon {{
                font-size: 64px;
                margin-bottom: 24px;
                opacity: 0.5;
                animation: float 3s ease-in-out infinite;
            }}

            @keyframes float {{
                0%, 100% {{ transform: translateY(0); }}
                50% {{ transform: translateY(-10px); }}
            }}

            .empty-state-heading {{
                font-size: 24px;
                font-weight: 600;
                color: #e6edf3;
                margin-bottom: 12px;
            }}

            .empty-state-message {{
                font-size: 15px;
                color: #8b949e;
                max-width: 400px;
                margin-bottom: 32px;
                line-height: 1.6;
            }}

            .empty-state-cta {{
                padding: 12px 28px;
                background: #1f6feb;
                color: #fff;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s ease;
                text-decoration: none;
                display: inline-block;
            }}

            .empty-state-cta:hover {{
                background: #1158c7;
                transform: scale(1.05);
                box-shadow: 0 4px 16px rgba(31, 111, 235, 0.3);
            }}

            .empty-state-cta:active {{
                transform: scale(0.98);
            }}
        </style>

        <div class="empty-state-container">
            <div class="empty-state-icon">{icon}</div>
            <div class="empty-state-heading">{heading}</div>
            <div class="empty-state-message">{message}</div>
            {'<button class="empty-state-cta" onclick="window.parent.postMessage({type: \'streamlit:setComponentValue\', value: true}, \'*\')">' + cta_text + '</button>' if cta_text else ''}
        </div>
        """

        st.markdown(empty_state_html, unsafe_allow_html=True)

        # Handle CTA click if callback provided
        if cta_text and cta_callback:
            if st.button(cta_text, key=f"empty_cta_{id(heading)}"):
                cta_callback()

    @staticmethod
    def no_competitors():
        """Pre-configured empty state for no competitors."""
        EmptyState.show(
            heading="No competitors found",
            message="Start by entering your brand brief above. We'll analyze your market and identify key competitors automatically.",
            icon="🔍"
        )

    @staticmethod
    def no_data():
        """Pre-configured empty state for missing data."""
        EmptyState.show(
            heading="No data available",
            message="We couldn't extract any design data from this website. This might be due to JavaScript-heavy content or access restrictions.",
            icon="📊"
        )

    @staticmethod
    def loading_placeholder():
        """Pre-configured empty state during loading."""
        EmptyState.show(
            heading="Loading...",
            message="Please wait while we analyze your brand and competitors.",
            icon="⏳"
        )


class SkeletonLoader:
    """Phase 4.4: Skeleton loading placeholders."""

    @staticmethod
    def card(count: int = 1, height: int = 200):
        """Display skeleton card loaders."""
        skeleton_html = f"""
        <style>
            @keyframes shimmer {{
                0% {{ background-position: -1000px 0; }}
                100% {{ background-position: 1000px 0; }}
            }}

            .skeleton-container {{
                display: flex;
                flex-direction: column;
                gap: 16px;
                margin: 20px 0;
            }}

            .skeleton-card {{
                background: linear-gradient(
                    90deg,
                    #161b22 0%,
                    #1f242f 50%,
                    #161b22 100%
                );
                background-size: 1000px 100%;
                animation: shimmer 2s infinite linear;
                border-radius: 12px;
                height: {height}px;
                border: 1px solid #30363d;
            }}
        </style>

        <div class="skeleton-container">
            {''.join([f'<div class="skeleton-card"></div>' for _ in range(count)])}
        </div>
        """

        st.markdown(skeleton_html, unsafe_allow_html=True)

    @staticmethod
    def text_lines(count: int = 3, short_last: bool = True):
        """Display skeleton text line loaders."""
        skeleton_html = f"""
        <style>
            @keyframes shimmer {{
                0% {{ background-position: -1000px 0; }}
                100% {{ background-position: 1000px 0; }}
            }}

            .skeleton-text-container {{
                display: flex;
                flex-direction: column;
                gap: 10px;
                margin: 20px 0;
            }}

            .skeleton-text {{
                background: linear-gradient(
                    90deg,
                    #161b22 0%,
                    #1f242f 50%,
                    #161b22 100%
                );
                background-size: 1000px 100%;
                animation: shimmer 2s infinite linear;
                border-radius: 6px;
                height: 16px;
            }}

            .skeleton-text.short {{
                width: 60%;
            }}
        </style>

        <div class="skeleton-text-container">
            {''.join([f'<div class="skeleton-text{" short" if i == count - 1 and short_last else ""}"></div>' for i in range(count)])}
        </div>
        """

        st.markdown(skeleton_html, unsafe_allow_html=True)

    @staticmethod
    def color_palette(swatch_count: int = 8):
        """Display skeleton color palette loader."""
        skeleton_html = f"""
        <style>
            @keyframes shimmer {{
                0% {{ background-position: -1000px 0; }}
                100% {{ background-position: 1000px 0; }}
            }}

            .skeleton-palette {{
                display: grid;
                grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
                gap: 12px;
                margin: 20px 0;
            }}

            .skeleton-swatch {{
                background: linear-gradient(
                    90deg,
                    #161b22 0%,
                    #1f242f 50%,
                    #161b22 100%
                );
                background-size: 1000px 100%;
                animation: shimmer 2s infinite linear;
                border-radius: 12px;
                padding-bottom: 100%;
                position: relative;
            }}
        </style>

        <div class="skeleton-palette">
            {''.join([f'<div class="skeleton-swatch"></div>' for _ in range(swatch_count)])}
        </div>
        """

        st.markdown(skeleton_html, unsafe_allow_html=True)

    @staticmethod
    def brand_universe():
        """Display skeleton loader for brand universe map."""
        skeleton_html = """
        <style>
            @keyframes shimmer {
                0% { background-position: -1000px 0; }
                100% { background-position: 1000px 0; }
            }

            @keyframes pulse {
                0%, 100% { opacity: 0.6; }
                50% { opacity: 1; }
            }

            .skeleton-universe {
                width: 100%;
                height: 500px;
                background: linear-gradient(
                    90deg,
                    #161b22 0%,
                    #1f242f 50%,
                    #161b22 100%
                );
                background-size: 1000px 100%;
                animation: shimmer 2s infinite linear;
                border-radius: 16px;
                border: 1px solid #30363d;
                position: relative;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            .skeleton-universe::after {
                content: '🌐';
                font-size: 64px;
                opacity: 0.3;
                animation: pulse 2s ease-in-out infinite;
            }
        </style>

        <div class="skeleton-universe"></div>
        """

        st.markdown(skeleton_html, unsafe_allow_html=True)
