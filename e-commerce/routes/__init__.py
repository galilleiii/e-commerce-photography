

from .auth import auth_bp as auth
from .bookings import bookings_bp as bookings
from .packages import packages_bp as packages
from .testimonials import testimonials_bp as testimonials
from .users import users_bp as users

__all__ = ["auth", "bookings", "packages", "testimonials", "users"]
