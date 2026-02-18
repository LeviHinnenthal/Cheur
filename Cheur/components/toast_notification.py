"""
Phase 4.2: Toast Notification System
Streamlit-compatible toast notifications with animations
"""

import streamlit as st
from typing import Literal

ToastType = Literal["success", "error", "warning", "info"]

class ToastNotification:
    """Phase 4.2: Modern toast notification system."""

    ICONS = {
        "success": "✓",
        "error": "✕",
        "warning": "⚠",
        "info": "ℹ"
    }

    @staticmethod
    def show(
        message: str,
        toast_type: ToastType = "info",
        title: str = None,
        duration: int = 5000,
        show_progress: bool = True
    ):
        """
        Display a toast notification.

        Args:
            message: The notification message
            toast_type: Type of toast (success, error, warning, info)
            title: Optional title (defaults based on type)
            duration: Duration in milliseconds
            show_progress: Whether to show progress bar
        """

        # Default titles
        default_titles = {
            "success": "Success",
            "error": "Error",
            "warning": "Warning",
            "info": "Info"
        }

        title = title or default_titles[toast_type]
        icon = ToastNotification.ICONS[toast_type]

        # Generate unique ID for this toast
        import random
        toast_id = f"toast_{random.randint(1000, 9999)}"

        toast_html = f"""
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

            .toast-container-{toast_id} {{
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 9999;
                font-family: 'Inter', sans-serif;
            }}

            .toast-{toast_id} {{
                background: linear-gradient(135deg, #161b22 0%, #1a1f2e 100%);
                border-left: 4px solid {'#3fb950' if toast_type == 'success' else '#f85149' if toast_type == 'error' else '#d29922' if toast_type == 'warning' else '#1f6feb'};
                border-radius: 8px;
                padding: 16px 20px 16px 16px;
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.5);
                display: flex;
                align-items: flex-start;
                gap: 12px;
                min-width: 300px;
                max-width: 400px;
                color: #e6edf3;
                font-size: 14px;
                position: relative;
                overflow: hidden;
                animation: slideIn 0.4s cubic-bezier(0.4, 0, 0.2, 1) forwards;
            }}

            @keyframes slideIn {{
                from {{
                    transform: translateX(450px);
                    opacity: 0;
                }}
                to {{
                    transform: translateX(0);
                    opacity: 1;
                }}
            }}

            @keyframes slideOut {{
                to {{
                    transform: translateX(450px) scale(0.8);
                    opacity: 0;
                }}
            }}

            .toast-icon-{toast_id} {{
                width: 24px;
                height: 24px;
                flex-shrink: 0;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 18px;
                font-weight: bold;
                color: {'#3fb950' if toast_type == 'success' else '#f85149' if toast_type == 'error' else '#d29922' if toast_type == 'warning' else '#58a6ff'};
                animation: {'iconPop' if toast_type == 'success' else 'iconShake' if toast_type == 'error' else 'none'} 0.4s ease;
            }}

            @keyframes iconPop {{
                0% {{ transform: scale(0); }}
                50% {{ transform: scale(1.2); }}
                100% {{ transform: scale(1); }}
            }}

            @keyframes iconShake {{
                0%, 100% {{ transform: translateX(0); }}
                25% {{ transform: translateX(-4px); }}
                75% {{ transform: translateX(4px); }}
            }}

            .toast-content-{toast_id} {{
                flex: 1;
            }}

            .toast-title-{toast_id} {{
                font-weight: 600;
                margin-bottom: 4px;
                color: #e6edf3;
            }}

            .toast-message-{toast_id} {{
                font-size: 13px;
                color: #8b949e;
                line-height: 1.5;
            }}

            .toast-close-{toast_id} {{
                width: 24px;
                height: 24px;
                border-radius: 4px;
                background: transparent;
                border: none;
                color: #8b949e;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.2s ease;
                font-size: 18px;
                padding: 0;
                flex-shrink: 0;
            }}

            .toast-close-{toast_id}:hover {{
                background: rgba(139, 148, 158, 0.15);
                color: #e6edf3;
            }}

            .toast-progress-{toast_id} {{
                position: absolute;
                bottom: 0;
                left: 0;
                height: 3px;
                background: {'linear-gradient(90deg, #3fb950, #56d364)' if toast_type == 'success' else 'linear-gradient(90deg, #f85149, #ff7b72)' if toast_type == 'error' else 'linear-gradient(90deg, #d29922, #f5c55c)' if toast_type == 'warning' else 'linear-gradient(90deg, #1f6feb, #58a6ff)'};
                width: 100%;
                animation: progress {duration}ms linear forwards;
            }}

            @keyframes progress {{
                from {{ width: 100%; }}
                to {{ width: 0%; }}
            }}
        </style>

        <div class="toast-container-{toast_id}">
            <div class="toast-{toast_id}" id="toast-{toast_id}">
                <div class="toast-icon-{toast_id}">{icon}</div>
                <div class="toast-content-{toast_id}">
                    <div class="toast-title-{toast_id}">{title}</div>
                    <div class="toast-message-{toast_id}">{message}</div>
                </div>
                <button class="toast-close-{toast_id}" onclick="closeToast_{toast_id}()">×</button>
                {f'<div class="toast-progress-{toast_id}"></div>' if show_progress else ''}
            </div>
        </div>

        <script>
            function closeToast_{toast_id}() {{
                const toast = document.getElementById('toast-{toast_id}');
                toast.style.animation = 'slideOut 0.3s ease forwards';
                setTimeout(() => {{
                    toast.parentElement.remove();
                }}, 300);
            }}

            // Auto-close after duration
            setTimeout(() => {{
                closeToast_{toast_id}();
            }}, {duration});
        </script>
        """

        st.markdown(toast_html, unsafe_allow_html=True)

    @staticmethod
    def success(message: str, title: str = "Success", duration: int = 3000):
        """Show success toast."""
        ToastNotification.show(message, "success", title, duration)

    @staticmethod
    def error(message: str, title: str = "Error", duration: int = 5000):
        """Show error toast."""
        ToastNotification.show(message, "error", title, duration)

    @staticmethod
    def warning(message: str, title: str = "Warning", duration: int = 4000):
        """Show warning toast."""
        ToastNotification.show(message, "warning", title, duration)

    @staticmethod
    def info(message: str, title: str = "Info", duration: int = 3000):
        """Show info toast."""
        ToastNotification.show(message, "info", title, duration)
