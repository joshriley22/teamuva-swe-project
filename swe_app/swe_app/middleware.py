from django.shortcuts import redirect
from django.urls import reverse, resolve

EXEMPT_URLS = [
    '/',                            # home
    reverse('users_login'),         # /account/login/
    reverse('users_signup'),        # /account/signup/
    reverse('users_google_auth'),   # /account/google/auth/
    reverse('users_google_callback'),  # /account/google/callback/
]

USER_ADMIN_ALLOWED_URL_NAMES = [
    'users_login',
    'users_logout',
    'users_google_auth',
    'users_google_callback',
    'users_admin_dashboard',
    'promote_member',
    'demote_officer',
    'remove_member',
    'create_cio',
    'delete_cio',
]

# Source / AI Citation
# Description: Gate added to LoginRequiredMiddleware that redirects authenticated members to the
#   pick-CIO or pending-approval page until they have a CIO and have been approved by an officer
# AI Use: Generated with Claude (Anthropic) on 2026-04-27.
#   Prompt: "Extend the existing LoginRequiredMiddleware so members without a CIO get sent to a
#     pick-CIO page, and members who have a CIO but haven't been approved yet get sent to a
#     pending-approval page. Officers and user_admins should be unaffected."
# Notes: GATED_USER_ALLOWED_URL_NAMES whitelists the pages the gated user is still allowed to hit
#   (login, logout, the two gating pages themselves) so they don't bounce in a redirect loop.
# URL names that gated (unapproved or no-CIO) users may still hit.
GATED_USER_ALLOWED_URL_NAMES = [
    'users_login',
    'users_logout',
    'users_pending',
    'users_pick_cio',
]


class LoginRequiredMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        """
        This will check whether user is authenticated or not for every request
        to urls not in EXEMPT_URLS. If not, it will redirect them to the login page.
        Additionally, if the user is a user_admin, they are restricted to only
        USER_ADMIN_ALLOWED_URL_NAMES and redirected to the admin dashboard otherwise.
        Members who haven't been approved (or who haven't picked a CIO yet) are
        redirected to the pending / pick-CIO page until that's resolved."""
        if request.user.is_authenticated and getattr(request.user, 'status', None) == 'user_admin':
            if resolve(request.path).url_name not in USER_ADMIN_ALLOWED_URL_NAMES:
                return redirect(reverse('users_admin_dashboard'))
        elif request.user.is_authenticated and getattr(request.user, 'status', None) == 'member':
            url_name = resolve(request.path).url_name
            if url_name not in GATED_USER_ALLOWED_URL_NAMES:
                if request.user.cio is None:
                    return redirect(reverse('users_pick_cio'))
                if not getattr(request.user, 'is_approved', False):
                    return redirect(reverse('users_pending'))
        elif not request.user.is_authenticated and request.path not in EXEMPT_URLS:
            # otherwise if the user is not logged in, redirect them to the login page.
            return redirect(f"{reverse('users_login')}?next={request.path}")
        return self.get_response(request)
