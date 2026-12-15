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
# Importamos una herramienta para detectar si estamos en celular o computadora
from kivy.utils import platform
# Importamos las medidas inteligentes (dp para espacios y sp para letras) que se adaptan a cualquier pantalla Android
from kivy.metrics import dp, sp
# Importamos la ventana para configurar el tamaño solo si probamos en computadora
from kivy.core.window import Window

# Si abrimos la app en una computadora, simulamos tamaño de celular; en Android ocupa toda la pantalla automáticamente
if platform not in ["android", "ios"]:
    Window.size = (360, 740)


# Diccionario que relaciona los signos de suma, resta, multiplicación y división con su operación real
OPERADORES_BINARIOS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}

# Diccionario para manejar números positivos o negativos al inicio (como -5 + 3)
OPERADORES_UNITARIOS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


# Función segura para calcular las cuentas sin permitir código peligroso
def evaluar_expresion(expresion):
    # Si alguien escribe una operación extremadamente larga, detenemos el cálculo
    if len(expresion) > 200:
        raise ValueError("Expresion demasiado larga")

    # Convertimos el texto de la pantalla en una estructura matemática ordenada
    arbol = ast.parse(expresion, mode="eval")

    # Revisamos pieza por pieza la operación para resolverla paso a paso
    def evaluar(nodo):
        # Si es la operación completa, entramos a revisar su contenido
        if isinstance(nodo, ast.Expression):
            return evaluar(nodo.body)
        # Si la pieza es un número, verificamos que sea un número real y lo devolvemos
        if isinstance(nodo, ast.Constant):
            if isinstance(nodo.value, (int, float)) and not isinstance(nodo.value, bool):
                return nodo.value
            raise ValueError("Solo se permiten numeros")
        # Si es una cuenta entre dos números (ej. 4 + 5), resolvemos cada lado y aplicamos el signo
        if isinstance(nodo, ast.BinOp) and type(nodo.op) in OPERADORES_BINARIOS:
            izquierda = evaluar(nodo.left)
            derecha = evaluar(nodo.right)
            return OPERADORES_BINARIOS[type(nodo.op)](izquierda, derecha)
        # Si es un signo delante de un número (ej. -8), le aplicamos ese signo
        if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in OPERADORES_UNITARIOS:
            return OPERADORES_UNITARIOS[type(nodo.op)](evaluar(nodo.operand))
        # Si aparece cualquier símbolo raro que no sea matemática básica, lanzamos un error
        raise ValueError("Expresion no permitida")

    # Devolvemos el resultado final ya calculado
    return evaluar(arbol)


# Creamos la estructura principal de nuestra calculadora que llenará toda la pantalla
class CalculadoraConHistorial(BoxLayout):

    # Esta función se ejecuta automáticamente apenas abre la aplicación
    def __init__(self, **kwargs):
        # Preparamos la caja principal asegurándonos de que funcione bien
        super().__init__(**kwargs)
        # Ordenamos todo lo que pongamos adentro de arriba hacia abajo (vertical)
        self.orientation = "vertical"
        # Dejamos un margen alrededor adaptado a la pantalla del teléfono usando dp
        self.padding = dp(12)
        # Dejamos una separación adaptada entre cada sección usando dp
        self.spacing = dp(10)

        # --- SECCIÓN 1: EL HISTORIAL ---
        # Creamos la caja deslizable que ocupará el 28% superior de la pantalla del celular
        self.caja_deslizable = ScrollView(size_hint=(1, 0.28))

        # Creamos el texto donde se irán anotando las cuentas viejas
        self.texto_historial = Label(
            text="Historial:\n",  # Texto inicial
            font_size=sp(18),  # Tamaño de letra adaptable a pantallas de celular (sp)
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
        # Creamos la pantalla donde se ven los números ocupando el 14% de la altura
        self.pantalla = Label(
            text="0",  # Empieza mostrando un cero
            font_size=sp(48),  # Letra grande y adaptable para pantallas de celular
            size_hint=(1, 0.14),  # Ocupa el 14% de la altura total del teléfono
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
        # Creamos una cuadrícula de 4 columnas que ocupa el 58% inferior de la pantalla
        cuadricula_botones = GridLayout(cols=4, spacing=dp(8), size_hint=(1, 0.58))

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
            "Limpiar",
        ]

        # Recorremos la lista botón por botón para fabricarlos y ponerlos en pantalla
        for simbolo in lista_botones:
            # Creamos un botón nuevo con letra adaptable al celular
            boton = Button(
                text=simbolo,  # Lo que dice el botón
                font_size=sp(22),  # Tamaño de letra cómodo para tocar con el dedo en Android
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
        elif simbolo in ["C", "Borrar", "Limpiar"]:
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

        # Si presionaste "Limpiar", borramos todo el historial guardado
        elif tecla == "Limpiar":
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
                # Calculamos el resultado usando nuestra función segura
                resultado_numero = evaluar_expresion(texto_actual)
                # Si el resultado termina en .0 (ejemplo: 8.0), lo dejamos como número entero (8)
                if isinstance(resultado_numero, float) and resultado_numero.is_integer():
                    resultado_numero = int(resultado_numero)
                # Convertimos el número final a texto para poder mostrarlo
                resultado = str(resultado_numero)
                # Anotamos la operación y su resultado en la sección del historial
                self.texto_historial.text += f"{texto_actual} = {resultado}\n"
                # Mostramos el resultado final en la pantalla grande
                self.pantalla.text = resultado
            # Si hubo algún error (como dividir entre cero o dejar un signo suelto), mostramos "Error"
            except (ArithmeticError, RecursionError, SyntaxError, ValueError, TypeError):
                self.pantalla.text = "Error"

        # Si presionaste cualquier número o signo (+, -, *, /)
        else:
            # Si en la pantalla solo había un "0" o la palabra "Error", lo reemplazamos por lo nuevo
            if texto_actual in ["0", "Error"]:
                # Evitamos que empiece con un signo de multiplicar o dividir
                if tecla not in ["/", "*"]:
                    self.pantalla.text = tecla
            # Si ya había números escritos, revisamos antes de pegar el nuevo
            else:
                # Evitamos escribir dos signos o puntos seguidos (como "5++" o "3..")
                if tecla in ["+", "-", "*", "/", "."]:
                    if texto_actual[-1] in ["+", "-", "*", "/", "."]:
                        return
                # Pegamos el nuevo número o signo al final de lo que ya estaba escrito
                self.pantalla.text += tecla


# Creamos la aplicación final que envolverá nuestra calculadora
class MiAppCalculadora(App):

    # Esta función construye la ventana final en pantalla completa en Android
    def build(self):
        # Le ponemos un título a la aplicación
        self.title = "Calculadora con Historial"
        # Devolvemos nuestra calculadora lista para usarse
        return CalculadoraConHistorial()


# Esta línea comprueba que estemos ejecutando este archivo directamente y arranca la app
if __name__ == "__main__":
    MiAppCalculadora().run()
