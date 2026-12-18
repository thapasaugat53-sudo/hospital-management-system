from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from accounts.decorators import patient_required, admin_required, receptionist_required
from appointments.models import Appointment
from .forms import BillForm
from .models import Bill


@receptionist_required
def create_bill(request, appointment_id):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    if request.method == "POST":

        form = BillForm(request.POST)

        if form.is_valid():

            bill = form.save(commit=False)

            bill.patient = appointment.patient
            bill.doctor = appointment.doctor
            bill.appointment = appointment

            bill.save()

            return redirect("bill_detail", bill.id)

    else:

        form = BillForm()

    return render(
        request,
        "billing/create_bill.html",
        {
            "form": form,
            "appointment": appointment,
        }
    )

@login_required
def bill_detail(request, bill_id):
    bill = get_object_or_404(Bill, id=bill_id)

    profile = getattr(request.user, "profile", None)

    if not profile:
        return redirect("login")

    if profile.role in ["ADMIN", "RECEPTIONIST"]:
        pass

    elif profile.role == "PATIENT":
        if bill.patient != request.user.patient:
            return redirect("patient_bills")

    else:
        return redirect("dashboard")

    return render(
        request,
        "billing/bill_detail.html",
        {"bill": bill}
    )

@patient_required
def patient_bills(request):

    bills = Bill.objects.filter(
        patient=request.user.patient
    ).select_related(
        "doctor__user",
        "appointment"
    ).order_by("-created_at")

    return render(
        request,
        "billing/patient_bills.html",
        {
            "bills": bills,
        }
    )


@admin_required
def billing_list(request):

    bills = Bill.objects.select_related(
        "patient",
        "doctor__user",
        "appointment"
    ).order_by("-created_at")

    return render(
        request,
        "billing/billing_list.html",
        {
            "bills": bills,
        }
    )