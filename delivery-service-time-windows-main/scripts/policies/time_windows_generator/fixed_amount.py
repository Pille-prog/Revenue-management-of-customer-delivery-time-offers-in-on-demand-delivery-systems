from lib.policies.time_windows_generator.fixed_amount.fixed_amount import \
    FixedAmountTimeWindowsGenerator

#Se ofrecen 8 ventanas de tiempos cada una con duración 1 hora.
#Las ventanas empiezan cada 0.5 unidades de tiempo (esto hace que se solapen parcialmente).
#El servicio termina a las 16.0 unidades de tiempo.

def fixed_amount_time_windows_generator():
    return FixedAmountTimeWindowsGenerator(
        number_of_windows = 1,
        #window_widths = [0.5,1.0,1.5,2.0,2.5,3.0,3.5,4.0],
        window_widths = None,
        window_offset = 0.5,
        end_of_service_time = 16.0
    )
 