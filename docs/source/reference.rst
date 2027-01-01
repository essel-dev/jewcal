API Reference
=============

.. currentmodule:: jewcal

JewCal Class
------------

.. autoclass:: JewCal
    :members:

JewishDate & Month
------------------

.. autoclass:: JewishDate
    :members:

.. autoclass:: Month
   :members:
   :member-order: bysource
   :undoc-members:

Events & Action
---------------

.. autoclass:: Events
    :members:
    :exclude-members: weekday, month, day, diaspora

.. autoclass:: Action
   :members:
   :member-order: bysource
   :undoc-members:

Location & Zmanim
-----------------

.. autoclass:: Location
    :members:

.. autoclass:: Zmanim
    :members:
    :exclude-members: gregorian_date, location, set_hadlokas_haneiros

CLI
---

Invoke ``jewcal`` from the command line (or ``python -m jewcal``):

.. argparse::
   :module: jewcal.__main__
   :func: _build_parser
   :prog: jewcal
