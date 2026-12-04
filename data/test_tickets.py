# Ejemplo, no se incluye en el descubrimiento de pruebas del motor.
from data.tickets import Ticket

def regression():
    t = Ticket()
    t.close()
    assert t.closed is True
