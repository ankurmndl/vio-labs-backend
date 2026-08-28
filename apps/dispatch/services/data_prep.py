# # # from apps.bookings.models import Booking
# # # from apps.users.models import User
# # # from apps.labs.models import Lab


# # # def get_optimization_data(lab_id, available_phlebo_ids=None):
# # #     try:
# # #         lab = Lab.objects.get(id=lab_id)
# # #     except Lab.DoesNotExist:
# # #         return {
# # #             "error": "Lab not found.",
# # #             "lab": None,
# # #             "bookings": [],
# # #             "phlebotomists": [],
# # #         }

# # #     # 🔥 Only BOOKED (not assigned yet)
# # #     bookings_qs = Booking.objects.filter(
# # #         lab=lab,
# # #         status="BOOKED",
# # #         latitude__isnull=False,
# # #         longitude__isnull=False
# # #     ).values("id", "latitude", "longitude")

# # #     # 🔥 Phlebotomists
# # #     phlebos_qs = User.objects.filter(
# # #         lab=lab,
# # #         role="PHLEBOTOMIST",
# # #         is_active=True
# # #     )

# # #     if available_phlebo_ids:
# # #         phlebos_qs = phlebos_qs.filter(id__in=available_phlebo_ids)

# # #     phlebos_qs = phlebos_qs.values("id")

# # #     # 🧠 Format bookings
# # #     bookings = []
# # #     for b in bookings_qs:
# # #         bookings.append({
# # #             "id": str(b["id"]),
# # #             "lat": float(b["latitude"]),
# # #             "lng": float(b["longitude"]),
# # #             "duration": 15,  # default (can improve later)
# # #         })

# # #     # 🧠 Format phlebos
# # #     phlebotomists = []
# # #     for p in phlebos_qs:
# # #         phlebotomists.append({
# # #             "id": str(p["id"]),
# # #             "max_tasks": 5,  # configurable later
# # #         })

# # #     return {
# # #         "lab": {
# # #             "lat": float(lab.latitude) if lab.latitude else 0,
# # #             "lng": float(lab.longitude) if lab.longitude else 0,
# # #         },
# # #         "bookings": bookings,
# # #         "phlebotomists": phlebotomists
# # #     }

# # # ABOVE WAS WORKING

# # from apps.bookings.models import Booking
# # from apps.users.models import User
# # from apps.labs.models import Lab


# # def get_optimization_data(
# #     lab_id,
# #     dispatch_date,
# #     available_phlebo_ids=None,
# # ):
# #     try:
# #         lab = Lab.objects.get(id=lab_id)

# #     except Lab.DoesNotExist:
# #         return {
# #             "error": "Lab not found.",
# #             "lab": None,
# #             "bookings": [],
# #             "phlebotomists": [],
# #         }

# #     # ---------------------------------------------------------
# #     # BOOKINGS
# #     # ---------------------------------------------------------

# #     bookings_qs = Booking.objects.filter(
# #         lab=lab,
# #         status=Booking.Status.BOOKED,
# #         scheduled_at__date=dispatch_date,
# #         latitude__isnull=False,
# #         longitude__isnull=False,
# #     ).values(
# #         "id",
# #         "latitude",
# #         "longitude",
# #     )

# #     # ---------------------------------------------------------
# #     # PHLEBOTOMISTS
# #     # ---------------------------------------------------------

# #     phlebos_qs = User.objects.filter(
# #         lab=lab,
# #         role="PHLEBOTOMIST",
# #         is_active=True,
# #     )

# #     if available_phlebo_ids:
# #         phlebos_qs = phlebos_qs.filter(
# #             id__in=available_phlebo_ids
# #         )

# #     phlebos_qs = phlebos_qs.values("id")

# #     # ---------------------------------------------------------
# #     # FORMAT BOOKINGS
# #     # ---------------------------------------------------------

# #     bookings = []

# #     for b in bookings_qs:
# #         bookings.append(
# #             {
# #                 "id": str(b["id"]),
# #                 "lat": float(b["latitude"]),
# #                 "lng": float(b["longitude"]),
# #                 "duration": 15,
# #             }
# #         )

# #     # ---------------------------------------------------------
# #     # FORMAT PHLEBOTOMISTS
# #     # ---------------------------------------------------------

# #     phlebotomists = []

# #     for p in phlebos_qs:
# #         phlebotomists.append(
# #             {
# #                 "id": str(p["id"]),
# #                 "max_tasks": 5,
# #             }
# #         )

# #     # ---------------------------------------------------------
# #     # RETURN
# #     # ---------------------------------------------------------

# #     return {
# #         "lab": {
# #             "lat": float(lab.latitude)
# #             if lab.latitude
# #             else 0,
# #             "lng": float(lab.longitude)
# #             if lab.longitude
# #             else 0,
# #         },
# #         "bookings": bookings,
# #         "phlebotomists": phlebotomists,
# #     }

# # the code below working without the requires fasting requirement

# from apps.bookings.models import Booking
# from apps.users.models import User, PhlebotomistProfile
# from apps.labs.models import Lab


# def get_optimization_data(
#     lab_id,
#     dispatch_date,
#     available_phlebo_ids=None,
# ):
#     try:
#         lab = Lab.objects.get(id=lab_id)

#     except Lab.DoesNotExist:
#         return {
#             "error": "Lab not found.",
#             "lab": None,
#             "bookings": [],
#             "phlebotomists": [],
#         }

#     # ---------------------------------------------------------
#     # BOOKINGS
#     # ---------------------------------------------------------

#     bookings_qs = Booking.objects.filter(
#         lab=lab,
#         status=Booking.Status.BOOKED,
#         scheduled_at__date=dispatch_date,
#         latitude__isnull=False,
#         longitude__isnull=False,
#     ).values(
#         "id",
#         "latitude",
#         "longitude",
#     )

#     bookings = []

#     for b in bookings_qs:
#         bookings.append({
#             "id": str(b["id"]),
#             "lat": float(b["latitude"]),
#             "lng": float(b["longitude"]),
#             "duration": 15,
#         })

#     # ---------------------------------------------------------
#     # PHLEBOTOMISTS
#     # ---------------------------------------------------------

#     phlebos_qs = User.objects.filter(
#         lab=lab,
#         role=User.Role.PHLEBOTOMIST,
#         is_active=True,
#     )

#     if available_phlebo_ids:
#         phlebos_qs = phlebos_qs.filter(
#             id__in=available_phlebo_ids
#         )

#     phlebos_qs = phlebos_qs.select_related(
#         "phlebotomist_profile"
#     )

#     phlebotomists = []

#     for p in phlebos_qs:

#         try:
#             profile = p.phlebotomist_profile

#         except PhlebotomistProfile.DoesNotExist:
#             continue

#         # Home location is mandatory for V1 dispatch
#         if (
#             profile.home_latitude is None
#             or profile.home_longitude is None
#         ):
#             continue

#         phlebotomists.append({
#             "id": str(p.id),

#             "max_tasks": 6,

#             "home_address": profile.home_address,

#             "home_lat": float(
#                 profile.home_latitude
#             ),

#             "home_lng": float(
#                 profile.home_longitude
#             ),
#         })

#     # ---------------------------------------------------------
#     # LAB
#     # ---------------------------------------------------------

#     return {
#         "lab": {
#             "lat": float(lab.latitude),
#             "lng": float(lab.longitude),
#         },

#         "bookings": bookings,

#         "phlebotomists": phlebotomists,
#     }

from apps.bookings.models import Booking
from apps.users.models import User, PhlebotomistProfile
from apps.labs.models import Lab


def get_optimization_data(
    lab_id,
    dispatch_date,
    available_phlebo_ids=None,
):
    try:
        lab = Lab.objects.get(id=lab_id)

    except Lab.DoesNotExist:
        return {
            "error": "Lab not found.",
            "lab": None,
            "bookings": [],
            "phlebotomists": [],
        }

    # ---------------------------------------------------------
    # BOOKINGS
    # ---------------------------------------------------------

    bookings_qs = Booking.objects.filter(
        lab=lab,
        status=Booking.Status.BOOKED,
        scheduled_at__date=dispatch_date,
        latitude__isnull=False,
        longitude__isnull=False,
    ).prefetch_related(
        "booking_tests__test"
    )

    bookings = []

    for b in bookings_qs:

        # -----------------------------------------------------
        # FASTING
        #
        # A booking requires fasting if ANY of its
        # selected tests requires fasting.
        # -----------------------------------------------------

        requires_fasting = any(
            booking_test.test.requires_fasting
            for booking_test in b.booking_tests.all()
        )

        bookings.append({
            "id": str(b.id),

            "lat": float(
                b.latitude
            ),

            "lng": float(
                b.longitude
            ),

            "duration": 15,

            "requires_fasting": requires_fasting,
        })

    # ---------------------------------------------------------
    # PHLEBOTOMISTS
    # ---------------------------------------------------------

    phlebos_qs = User.objects.filter(
        lab=lab,
        role=User.Role.PHLEBOTOMIST,
        is_active=True,
    )

    if available_phlebo_ids:

        phlebos_qs = phlebos_qs.filter(
            id__in=available_phlebo_ids
        )

    phlebos_qs = phlebos_qs.select_related(
        "phlebotomist_profile"
    )

    phlebotomists = []

    for p in phlebos_qs:

        try:
            profile = p.phlebotomist_profile

        except PhlebotomistProfile.DoesNotExist:
            continue

        # -----------------------------------------------------
        # HOME LOCATION
        #
        # Mandatory for V1 dispatch.
        # -----------------------------------------------------

        if (
            profile.home_latitude is None
            or profile.home_longitude is None
        ):
            continue

        phlebotomists.append({
            "id": str(p.id),

            "max_tasks": 6,

            "home_address": profile.home_address,

            "home_lat": float(
                profile.home_latitude
            ),

            "home_lng": float(
                profile.home_longitude
            ),
        })

    # ---------------------------------------------------------
    # LAB
    # ---------------------------------------------------------

    return {
        "lab": {
            "lat": float(
                lab.latitude
            ),
            "lng": float(
                lab.longitude
            ),
            "dispatch_start_time": (lab.dispatch_start_time),
            "fasting_latest_time": (lab.fasting_latest_time),
        },
        "bookings": bookings,

        "phlebotomists": phlebotomists,
    }