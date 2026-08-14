const validarUserPass = () => {
  const regexUsuario = /^[a-zA-Z0-9._]+$/;
  const usuario = document.getElementById('usuario').value.trim();
  const contrasena = document.getElementById('contrasena').value.trim();
  const mensajeError = (!regexUsuario.test(usuario) && usuario !== '') ? 'El usuario solo permite letras, números, puntos (.) o guiones bajos (_).' : (usuario === '' && contrasena === '') ? 'Debe ingresar usuario y contraseña.' : (usuario === '') ? 'Debe ingresar usuario.' : (contrasena === '') ? 'Debe ingresar contraseña.' : null;
  return (mensajeError) ? mensajeError : true;
};

const mostrarError = (mensaje, e) => {
  if (e) e.preventDefault(); // cancelar carga automatica del form + elvio post al /login + resetea pantalla por mas que el msjError se vea   
  const jsError = document.getElementById('js-error');
  if (jsError) {//truthy o falsy => existe el objeto html en memoria o es null. Valida si el programador lo puso
    jsError.textContent = mensaje; 
    jsError.style.display = 'block';
  }
};

const domLoginCargado = () => {
  const form = document.querySelector('.form');
  if (!form) return; // Si no existe el formulario en la página, detiene la ejecución
  
  form.addEventListener('submit', (e) => {//orden superior se ejecuta con enter o click en btn => un event se ejecuta automatico al apretar submit
    const userValidado = validarUserPass();
    if (userValidado !== true)  mostrarError(userValidado, e); // si hay STRING es por que no es true/no páso
  });
};

document.addEventListener('DOMContentLoaded', domLoginCargado);//orden superior se ejecuta al cargar el dom en ram