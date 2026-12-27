import shutil
import subprocess
from unittest import skipUnless

from django import forms
from django.template.loader import render_to_string
from django.test import SimpleTestCase


class MovieForm(forms.Form):
    director = forms.ChoiceField(choices=[('7', 'Ada')])
    title = forms.CharField()
    rating = forms.IntegerField()
    country = forms.ChoiceField(choices=[('42', 'France')])


class DropdownTest(SimpleTestCase):
    @skipUnless(shutil.which('node'), 'Requires Node.js to run the rendered JavaScript')
    def test_separated_dropdowns(self):
        html = render_to_string('hot/hot.html', {
            'formset': forms.formset_factory(MovieForm)(),
            'errors_template': 'hot/errors.html',
            'hot_settings': '{}',
        })
        script = html.split('<script type="text/javascript">')[1].split('</script>')[0]
        # Capture the table settings and form fields without a browser.
        setup = """
            const assert = require('assert');
            const fields = [];
            const document = {getElementById() {}};
            function Handsontable() {}
            Handsontable.renderers = {registerRenderer() {}};
            function $() { return {css() {}, append(field) { fields.push(field); }}; }
            $.extend = Object.assign;
        """
        checks = """
            assert.deepStrictEqual(columns[0].source, ['Ada']);
            assert.deepStrictEqual(columns[3].source, ['France']);
            const values = ['Ada', 'Film', 5, 'France'];
            constructFormField(0, 0, fieldTypes[0], values);
            constructFormField(0, 3, fieldTypes[3], values);
            assert(fields[0].includes("value='7'"));
            assert(fields[1].includes("value='42'"));
        """
        subprocess.run(['node'], input=(setup + script + checks).encode(), check=True)
