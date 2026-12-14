import ast
import operator

# Importamos las piezas básicas de Kivy para construir nuestra aplicación
from kivy.app import App
# Importamos cajas invisibles que nos ayudan a ordenar las cosas una debajo de otra
from kivy.uix.boxlayout import BoxLayout
# Importamos una cuadrícula invisible para ordenar los botones como en una tabla
from kivy.uix.gridlayout import GridLayout
# Importamos el elemento que nos permite crear botones que se pueden presionar
from kivy.uix.button import Button
# Importamos el elemento que nos sirve para mostrar texto en la pantalla
from kivy.uix.label import Label
# Importamos un contenedor especial que permite deslizar hacia arriba y abajo si hay mucho texto
from kivy.uix.scrollview import ScrollView
# Importamos una herramienta para darle tamaño fijo a la ventana en la computadora
from kivy.core.window import Window

# Le damos un tamaño inicial a la ventana (ancho, alto) para que parezca un teléfono
Window.size = (360, 640)


OPERADORES_BINARIOS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

OPERADORES_UNITARIOS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def evaluar_expresion(expresion):
    """Evalua una expresion aritmetica sin ejecutar codigo arbitrario."""
    if len(expresion) > 200:
        raise ValueError("Expresion demasiado larga")

    arbol = ast.parse(expresion, mode="eval")

    def evaluar(nodo):
        if isinstance(nodo, ast.Expression):
            return evaluar(nodo.body)
        if isinstance(nodo, ast.Constant):
            if isinstance(nodo.value, (int, float)) and not isinstance(nodo.value, bool):
                return nodo.value
            raise ValueError("Solo se permiten numeros")
        if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES_BINARIOS:
            izquierda = evaluar(nodo.left)
            derecha = evaluar(nodo.right)
            return OPERADORES_BINARIOS[type(nodo.op)](izquierda, derecha)
        if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in OPERADORES_UNITARIOS:
            return OPERADORES_UNITARIOS[type(nodo.op)](evaluar(nodo.operand))
        raise ValueError("Expresion no permitida")

    return evaluar(arbol)


# Creamos la estructura principal de nuestra calculadora
class CalculadoraConHistorial(BoxLayout):

    # Esta función se ejecuta automáticamente apenas abre la aplicación
    def __init__(self, **kwargs):
        # Preparamos la caja principal asegurándonos de que funcione bien
        super().__init__(**kwargs)
        # Ordenamos todo lo que pongamos adentro de arriba hacia abajo (vertical)
        self.orientation = "vertical"
        # Dejamos un pequeño margen alrededor de los bordes de la ventana
        self.padding = 10
        # Dejamos un espacio de separación entre cada sección
        self.spacing = 10

        # --- SECCIÓN 1: EL HISTORIAL ---
        # Creamos la caja deslizable donde irá el historial de cuentas pasadas
        self.caja_deslizable = ScrollView(size_hint=(1, 0.25))

        # Creamos el texto donde se irán anotando las cuentas viejas
        self.texto_historial = Label(
            text="Historial:\n",  # Texto inicial
            font_size=16,  # Tamaño de la letra
            color=(0.7, 0.7, 0.7, 1),  # Color gris claro para las letras
            size_hint_y=None,  # Permitimos que crezca hacia abajo sin límite
            halign="right",  # Alineamos el texto a la derecha
            valign="top",  # Alineamos el texto hacia arriba
        )
        # Hacemos que el texto se ajuste al ancho de la pantalla y crezca según cuántas líneas tenga
        self.texto_historial.bind(
            width=lambda *x: setattr(
                self.texto_historial, "text_size", (self.texto_historial.width, None)
            ),
            texture_size=lambda *x: setattr(
                self.texto_historial, "height", self.texto_historial.texture_size[1]
            ),
        )

        # Metemos el texto del historial dentro de la caja deslizable
        self.caja_deslizable.add_widget(self.texto_historial)
        # Ponemos la caja deslizable en la parte superior de nuestra aplicación
        self.add_widget(self.caja_deslizable)

        # --- SECCIÓN 2: LA PANTALLA PRINCIPAL ---
        # Creamos la pantalla donde se ven los números que vamos escribiendo
        self.pantalla = Label(
            text="0",  # Empieza mostrando un cero
            font_size=45,  # Letra bien grande para ver claro
            size_hint=(1, 0.15),  # Ocupa el 15% de la altura total
            halign="right",  # Números pegados a la derecha
            valign="middle",  # Centrados verticalmente
        )
        # Ajustamos el área del texto para que respete la alineación a la derecha
        self.pantalla.bind(
            size=lambda *x: setattr(self.pantalla, "text_size", self.pantalla.size)
        )
        # Agregamos la pantalla debajo del historial
        self.add_widget(self.pantalla)

        # --- SECCIÓN 3: LOS BOTONES ---
        # Creamos una cuadrícula de 4 columnas para acomodar los botones
        cuadricula_botones = GridLayout(cols=4, spacing=8, size_hint=(1, 0.6))

        # Escribimos la lista de todos los botones en el orden en que queremos verlos
        lista_botones = [
            "C",
            "Borrar",
            "/",
            "*",
            "7",
            "8",
            "9",
            "-",
            "4",
            "5",
            "6",
            "+",
            "1",
            "2",
            "3",
            "=",
            "0",
            ".",
            "Limpiar Hist.",
        ]

        # Recorremos la lista botón por botón para fabricarlos y ponerlos en pantalla
        for simbolo in lista_botones:
            # Creamos un botón nuevo con el texto correspondiente
            boton = Button(
                text=simbolo,  # Lo que dice el botón
                font_size=22,  # Tamaño de la letra del botón
                background_normal="",  # Quitamos el estilo gris por defecto de Kivy
                background_color=self.elegir_color(
                    simbolo
                ),  # Le ponemos un color bonito
            )
            # Le decimos al botón qué hacer cuando alguien lo presione
            boton.bind(on_press=self.al_presionar_boton)
            # Metemos el botón ya terminado dentro de la cuadrícula
            cuadricula_botones.add_widget(boton)

        # Agregamos toda la cuadrícula de botones en la parte de abajo de la app
        self.add_widget(cuadricula_botones)

    # Función sencilla para darle colores distintos según el tipo de botón
    def elegir_color(self, simbolo):
        # Si es el botón de igual, lo pintamos de verde
        if simbolo == "=":
            return (0.2, 0.7, 0.3, 1)
        # Si son botones de borrar o limpiar, los pintamos de rojo suave
        elif simbolo in ["C", "Borrar", "Limpiar Hist."]:
            return (0.8, 0.3, 0.3, 1)
        # Si son signos matemáticos, los pintamos de naranja
        elif simbolo in ["/", "*", "-", "+"]:
            return (0.9, 0.5, 0.1, 1)
        # Si son números o el punto, los pintamos de gris oscuro
        else:
            return (0.25, 0.25, 0.25, 1)

    # Esta función controla toda la lógica cada vez que tocas un botón
    def al_presionar_boton(self, boton_tocado):
        # Guardamos lo que dice la pantalla en este momento
        texto_actual = self.pantalla.text
        # Guardamos el texto del botón que acabas de tocar
        tecla = boton_tocado.text

        # Si presionaste "C", reiniciamos la pantalla a cero
        if tecla == "C":
            self.pantalla.text = "0"

        # Si presionaste "Limpiar Hist.", borramos todo el historial guardado
        elif tecla == "Limpiar Hist.":
            self.texto_historial.text = "Historial:\n"

        # Si presionaste "Borrar", quitamos el último número o signo escrito
        elif tecla == "Borrar":
            # Si hay más de un carácter, cortamos el último
            if len(texto_actual) > 1:
                self.pantalla.text = texto_actual[:-1]
            # Si solo quedaba un número, volvemos a poner cero
            else:
                self.pantalla.text = "0"

        # Si presionaste "=", hacemos el cálculo matemático
        elif tecla == "=":
            try:
                resultado_numero = evaluar_expresion(texto_actual)
                if isinstance(resultado_numero, float) and resultado_numero.is_integer():
                    resultado_numero = int(resultado_numero)
                resultado = str(resultado_numero)
                # Anotamos la operación y su resultado en la sección del historial
                self.texto_historial.text += f"{texto_actual} = {resultado}\n"
                # Mostramos el resultado final en la pantalla grande
                self.pantalla.text = resultado
            except (ArithmeticError, RecursionError, SyntaxError, ValueError, TypeError):
                self.pantalla.text = "Error"

        # Si presionaste cualquier número o signo (+, -, *, /)
        else:
            # Si en la pantalla solo había un "0" o la palabra "Error", lo reemplazamos por lo nuevo
            if texto_actual in ["0", "Error"]:
                # Evitamos que empiece con un signo de multiplicar o dividir
                if tecla not in ["/", "*"]:
                    self.pantalla.text = tecla
            # Si ya había números escritos, simplemente pegamos el nuevo al final
            else:
                if tecla in ["+", "-", "*", "/", "."]:
                    if texto_actual[-1] in ["+", "-", "*", "/", "."]:
                        return
                self.pantalla.text += tecla


# Creamos la aplicación final que envolverá nuestra calculadora
class MiAppCalculadora(App):

    # Esta función construye la ventana final
    def build(self):
        # Le ponemos un título a la barra superior de la ventana
        self.title = "Calculadora con Historial"
        # Devolvemos nuestra calculadora lista para usarse
        return CalculadoraConHistorial()


# Esta línea comprueba que estemos ejecutando este archivo directamente y arranca la app
if __name__ == "__main__":
    MiAppCalculadora().run()