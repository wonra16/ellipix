"""Ellipix accounts, roles, admin panel, backup/restore and folder import (WS-7).

Standard library only, except passkeys and encrypted backups, which use ``cryptography`` when it is
installed (it ships with the product package) and say so plainly when it is not.
Account data lives in ``<data>/uyelik/``; the founder is set by configuration outside the data folder,
never through the API.
"""
