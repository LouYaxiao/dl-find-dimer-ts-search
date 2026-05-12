module dlf_phase_flag_mod
  use iso_c_binding, only: c_int
  implicit none
  integer(c_int), save :: dlf_phase_flag = 0
contains
  integer(c_int) function get_dlf_phase_flag() bind(C, name="get_dlf_phase_flag")
    implicit none
    get_dlf_phase_flag = dlf_phase_flag
  end function get_dlf_phase_flag
end module dlf_phase_flag_mod
