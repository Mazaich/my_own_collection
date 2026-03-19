#!/usr/bin/python

# Copyright: (c) 2018, Terry Jones <terry.jones@example.org>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = r'''
---
module: my_own_module
short_description: Creates a file with specified content on the remote host
description:
    - This module creates a text file on the remote host at the specified path with the given content.
    - If the file already exists and content differs, it will be overwritten when 'force' is true.
version_added: "1.0.0"
options:
    path:
        description: The path of the file to create.
        required: true
        type: str
    content:
        description: Content to write into the file.
        required: true
        type: str
    force:
        description: If 'yes', overwrite existing file when content differs. If 'no', do nothing if file exists.
        required: false
        type: bool
        default: false
author:
    - Your Name (@yourgithub)
'''

EXAMPLES = r'''
- name: Create a file with content
  my_own_module:
    path: /tmp/test.txt
    content: "Hello, World!"
    force: true
'''

RETURN = r'''
original_path:
    description: The original path provided.
    returned: always
    type: str
    sample: "/tmp/test.txt"
original_content:
    description: The original content provided.
    returned: always
    type: str
    sample: "Hello, World!"
changed:
    description: Whether the file was changed.
    returned: always
    type: bool
    sample: true
'''

from ansible.module_utils.basic import AnsibleModule
import os

def run_module():
    module_args = dict(
        path=dict(type='str', required=True),
        content=dict(type='str', required=True),
        force=dict(type='bool', required=False, default=False)
    )

    result = dict(
        changed=False,
        original_path='',
        original_content=''
    )

    module = AnsibleModule(
        argument_spec=module_args,
        supports_check_mode=True
    )

    path = module.params['path']
    content = module.params['content']
    force = module.params['force']

    result['original_path'] = path
    result['original_content'] = content

    # Check if file exists
    file_exists = os.path.isfile(path)

    if module.check_mode:
        # In check mode, determine if changes would be made
        if not file_exists:
            result['changed'] = True
        elif force:
            # Check if content differs
            try:
                with open(path, 'r') as f:
                    existing = f.read()
                if existing != content:
                    result['changed'] = True
            except Exception:
                result['changed'] = True
        module.exit_json(**result)

    # Perform changes
    if not file_exists:
        # Create file
        try:
            with open(path, 'w') as f:
                f.write(content)
            result['changed'] = True
        except Exception as e:
            module.fail_json(msg=f"Failed to create file: {str(e)}", **result)
    elif force:
        # Overwrite if content differs
        try:
            with open(path, 'r') as f:
                existing = f.read()
            if existing != content:
                with open(path, 'w') as f:
                    f.write(content)
                result['changed'] = True
        except Exception as e:
            module.fail_json(msg=f"Failed to write file: {str(e)}", **result)
    # else: file exists and not forced → nothing to do

    module.exit_json(**result)

def main():
    run_module()

if __name__ == '__main__':
    main()
