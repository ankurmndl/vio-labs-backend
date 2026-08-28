# # from apps.bookings.models import Booking
# # from apps.assignments.models import Assignment


# # def apply_dispatch_result(lab, result):
# #     created = []

# #     for key, booking_ids in result.items():
# #         phlebo_id = key.replace("phlebo_", "")

# #         for booking_id in booking_ids:
# #             booking = Booking.objects.get(id=booking_id)

# #             # avoid duplicates
# #             if Assignment.objects.filter(booking=booking).exists():
# #                 continue

# #             assignment = Assignment.objects.create(
# #                 lab=lab,
# #                 booking=booking,
# #                 phlebotomist_id=phlebo_id
# #             )

# #             # update booking status
# #             booking.status = "ASSIGNED"
# #             booking.save(update_fields=["status"])

# #             created.append(str(assignment.id))

# #     return created

# from django.db import transaction

# from apps.assignments.models import Assignment
# from apps.bookings.models import Booking


# @transaction.atomic
# def apply_dispatch_result(lab, result):
#     created = []

#     # Load all bookings in one query
#     booking_ids = [
#         booking_id
#         for booking_list in result.values()
#         for booking_id in booking_list
#     ]

#     bookings = Booking.objects.in_bulk(booking_ids)

#     for key, booking_id_list in result.items():
#         phlebo_id = key.replace("phlebo_", "")

#         for booking_id in booking_id_list:

#             booking = bookings.get(booking_id)

#             if booking is None:
#                 continue

#             # Skip only ACTIVE assignments
#             if Assignment.objects.filter(
#                 booking=booking,
#                 status__in=[
#                     Assignment.Status.PENDING,
#                     Assignment.Status.ACCEPTED,
#                     Assignment.Status.EN_ROUTE,
#                 ],
#             ).exists():
#                 continue

#             assignment = Assignment.objects.create(
#                 lab=lab,
#                 booking=booking,
#                 phlebotomist_id=phlebo_id,
#                 status=Assignment.Status.PENDING,
#             )

#             booking.status = Booking.Status.ASSIGNED
#             booking.save(
#                 update_fields=[
#                     "status",
#                     "updated_at",
#                 ]
#             )

#             created.append(str(assignment.id))

#     return created

from django.db import transaction
from uuid import UUID

from apps.assignments.models import Assignment
from apps.bookings.models import Booking


@transaction.atomic
def apply_dispatch_result(lab, result):
    created = []

    # Convert optimizer booking IDs from strings to UUIDs
    booking_ids = [
        UUID(booking_id)
        for booking_list in result.values()
        for booking_id in booking_list
    ]

    # Load all bookings in one query
    bookings = Booking.objects.in_bulk(booking_ids)

    for key, booking_id_list in result.items():
        phlebo_id = key.replace("phlebo_", "")

        for booking_id in booking_id_list:

            booking = bookings.get(UUID(booking_id))

            if booking is None:
                continue

            # Skip bookings that already have an active assignment
            active_assignment = Assignment.objects.filter(
                booking=booking,
                status__in=[
                    Assignment.Status.PENDING,
                    Assignment.Status.ACCEPTED,
                    Assignment.Status.EN_ROUTE,
                ],
            ).exists()

            if active_assignment:
                continue

            assignment = Assignment.objects.create(
                lab=lab,
                booking=booking,
                phlebotomist_id=phlebo_id,
                status=Assignment.Status.PENDING,
            )

            booking.status = Booking.Status.ASSIGNED
            booking.save(
                update_fields=[
                    "status",
                    "updated_at",
                ]
            )

            created.append(str(assignment.id))

    return created