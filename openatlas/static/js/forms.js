const variables = {}

/* Handle Accessibility Inputs */
function onActivateKeyInput(event) {
  if (
    event.key !== "Enter" &&
    event.key !== " "
  ) {
    return false;
  }
  event.stopPropagation();
  event.preventDefault();
  return true;
}

function validateSubmitHandler (form) {
  if (form.dataset.dateInvalid === 'true') {
    return;
  }
  if (typeof this.submitButton !== 'undefined') {
      if (this.submitButton.id === "insert_and_continue") $('#continue_').val('yes');
      if (this.submitButton.id === "insert_continue_sub") $('#continue_').val('sub');
      if (this.submitButton.id === "insert_continue_human_remains") $('#continue_').val('human_remains');
    $('button[type="submit"]').prop("disabled", true).text(translate.inProgress);
    form.submit();
  }
}

/* Show and hide function for value type input fields. Has to be outside of $(document).ready() */
function switch_value_type(id, el) {
  if (el.hasAttribute('show')) {
    el.removeAttribute('show');
    $(`.value-type-field.sub-of-${id}`).each(function () {
      this.classList.add('d-none');
    });
    $(`.value-type-field.sub-of-${id} .value-type-switcher`).each(function () {
      this.removeAttribute('show');
    });
  } else {
    $(`.value-type-field.direct-sub-of-${id}`).each(function () {
      this.classList.remove('d-none');
    });
    el.setAttribute('show', '');
  }
  el.setAttribute("aria-pressed", el.hasAttribute('show'));
}

$(document).ready(function () {

  /* Write selected DataTables checkboxes to hidden input */
  $('#checkbox-form').submit((a) => {
    ids = [];
    $('#checkbox-form .dataTable').DataTable().rows().nodes().to$().find('input[type="checkbox"]').each(
      function () {
        if ($(this).is(':checked')) {
          ids.push($(this).attr('value'));
        }
      });
    $('#checkbox_values').val(ids.length > 0 ? '[' + ids + ']' : '');
  });

  /* Needed for ajax bookmark functionality */
  $.ajaxSetup({
    beforeSend: function (xhr, settings) {
      if (!/^(GET|HEAD|OPTIONS|TRACE)$/i.test(settings.type) && !this.crossDomain) {
        xhr.setRequestHeader("X-CSRFToken", bookmark_csrf_token);
      }
    }
  });

  /* Show and hide function for reference systems */
  $("#reference-system-switcher").click(function () {
    $(".reference-system-switch").toggleClass('d-none');
    $(this).text(function (i, text) {
      return $.trim(text) === translate.show ? translate.hide : translate.show;
    })
  });

  /* Hide value type fields with class* wildcard selector */
  $('[class*="value-type-switch"]').addClass('display-none');

  $('#show_passwords').show()
  .change(function () {
    $('#password')[0].type = this.checked ? 'text' : 'password';
    $('#password2')[0].type = this.checked ? 'text' : 'password';
    if (document.getElementById('password_old')) {
      $('#password_old')[0].type = this.checked ? 'text' : 'password';
    }
  });

  /* Below section sets up validation for various forms */
  let v = $.validator;
  v.setDefaults({
    ignore: ".date-switch input, .year, .month, .day, .hour, .minute, .second",
  });

  v.addClassRules({
    integer: {digits: true},
    signed_integer: {signedInteger: true},
    email: {email: true},
    "value-type": {number: true}
  });

  v.addMethod('notEqual', function (value, element, param) {
    return this.optional(element) || value != $(param).val();
  }, 'This has to be different');

  v.addMethod('fileSize', function (value, element, param) {
    return this.optional(element) || element.files[0].size <= param;
  }, 'This file it too large, allowed are ' + maxFileSize + ' MB');

  v.addMethod("signedInteger", function (value, element) {
    return /^-?\d+$/i.test(value);
  }, 'Please enter a valid integer.');

  $("#password-form").validate({
    rules: {
      password: {minlength: minimumPasswordLength, notEqual: "#password_old"},
      password2: {equalTo: "#password"},
    }
  });

  $('#user-form').validate({
    rules: {
      password: {minlength: minimumPasswordLength},
      password2: {equalTo: '#password'}
    },
    submitHandler: validateSubmitHandler,
  });

  $('#file-form').validate({
    rules: {
      file: {fileSize: maxFileSize * 1024 * 1024}
    },
  });

  $("form").on('click', '#generate-password', function () {
    charset = '123456789abcdefghjklmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ';
    random_password = '';
    for (var i = 0; i < minimumPasswordLength; i++) {
      index = Math.floor(Math.random() * (charset.length));
      random_password += charset[index];
    }
    $("#password").val(random_password);
    $("#password2").val(random_password);
  })

  // Adding a generic submit handler to form validation
  .each(function () {
    $(this).validate({
      errorClass: "error",
      submitHandler: validateSubmitHandler,
    });
  });

  // Add required to reference precision if reference is set
  ['keyup', 'change'].forEach((listener) => {
    $("[id^=reference_system_id]").on(listener, function () {
      const select = $(`#reference_system_precision_${this.id.split('_').pop()}`);
      if (!this.value?.length)
        select.removeClass('required');
      else
        select.addClass('required');
    });
  })

  $("div[id*='-modal']").on('shown.bs.modal', function () {
    $("input[id*='-tree-search']").focus();
    $("input[type='search']").focus();
  });

  $('.extend-icon').click((a) => {
    if (a.currentTarget.id === 'extend-form-icon') {
      $('#extend-form-icon').hide();
      $('#extend-map-icon').show();
      $('.col-xl-4').toggleClass("col-xl-4").toggleClass("col-xl-10");
      $('.col-xl-8').toggleClass("col-xl-8").toggleClass("col-xl-2");
      return;
    }
    $('#extend-form-icon').show();
    $('#extend-map-icon').hide();
    $('.col-xl-10').toggleClass("col-xl-10").toggleClass("col-xl-4");
    $('.col-xl-2').toggleClass("col-xl-2").toggleClass("col-xl-8");
  });

  $(".modal").on('shown.bs.modal', function () {
    $(`#${this.id} input`)?.get(0)?.focus()
  });

  initDuplicateNameCheck();

});

function initDuplicateNameCheck() {
  const inputs = [...document.querySelectorAll('input[data-duplicate-check-class]')];
  const instances = inputs.map(attachDuplicateCheck).filter(Boolean);
  if (!instances.length) return;

  document.addEventListener('mousedown', (event) => {
    instances.forEach(({ container, box }) => {
      if (!box.hidden && !container.contains(event.target)) {
        box.hidden = true;
      }
    });
  });

  $(document).on('hidden.bs.modal', '.modal', function () {
    this.querySelectorAll('.duplicate-check-box').forEach((box) => {
      box.hidden = true;
    });
  });
}

function attachDuplicateCheck(input) {
  const container = input.parentElement;
  if (!container) return null;

  container.classList.add('position-relative');
  const box = document.createElement('div');
  box.className = 'duplicate-check-box bg-white border rounded shadow overflow-hidden';
  box.setAttribute('role', 'status');
  box.setAttribute('aria-live', 'polite');
  box.hidden = true;
  container.appendChild(box);

  const entityClass = input.dataset.duplicateCheckClass;
  const excludeId = input.dataset.excludeId || '';
  let timer = null;
  let controller = null;

  const fetchDuplicates = async (query, offset = 0) => {
    controller?.abort();
    controller = new AbortController();
    const params = new URLSearchParams({
      search: query,
      class_: entityClass,
      offset: String(offset),
      ...(excludeId ? { exclude_id: String(excludeId) } : {})
    });
    const response = await fetch(`/ajax/duplicate_check?${params}`, {
      credentials: 'same-origin',
      signal: controller.signal
    });
    if (!response.ok) return null;
    const html = await response.text();
    return input.value.trim() === query ? html : null;
  };

  $(input).on('input', () => {
    clearTimeout(timer);
    const query = input.value.trim();
    if (query.length < 2) {
      controller?.abort();
      box.innerHTML = '';
      box.hidden = true;
      return;
    }
    timer = setTimeout(async () => {
      try {
        const html = await fetchDuplicates(query);
        if (html === null) return;
        box.innerHTML = html;
        box.hidden = !html.trim();
      } catch (err) {
        if (err.name !== 'AbortError') box.hidden = true;
      }
    }, 300);
  });

  input.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !box.hidden) {
      event.stopPropagation();
      box.hidden = true;
    }
  });

  box.addEventListener('click', async (event) => {
    if (event.target.closest('.duplicate-check-close')) {
      event.stopPropagation();
      box.hidden = true;
      return;
    }

    const btn = event.target.closest('.duplicate-check-load-more');
    if (!btn || btn.disabled) return;
    event.preventDefault();
    event.stopPropagation();

    const originalText = btn.textContent;
    btn.disabled = true;
    btn.textContent = `${translate.inProgress}…`;
    try {
      const html = await fetchDuplicates(input.value.trim(), btn.dataset.offset || '0');
      if (html === null) return;
      btn.closest('.duplicate-check-footer')?.remove();
      if (html.trim()) {
        box.querySelector('.duplicate-check-list')?.insertAdjacentHTML('beforeend', html);
      }
    } catch (err) {
      if (err.name !== 'AbortError') {
        btn.disabled = false;
        btn.textContent = originalText;
      }
    }
  });

  return { container, box };
}

const closableBadge = (name, onclick = '') => `
  <div onclick="event.stopPropagation()" class="badge col-auto bg-gray">
    <div class="d-flex align-items-center">
      <span class="text-black">${name}</span>
      <button
      onclick="${onclick}"
      type="button"
      class="btn-close p-0 ms-1"
      aria-label="Close"
      ></button>
    </div>
  </div>`
