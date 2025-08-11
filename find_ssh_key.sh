#!/bin/bash
echo "🔍 Looking for SSH keys for instance i-0d234db4b5ead680a..."
echo

# Common locations for SSH keys
SSH_LOCATIONS=(
    "$HOME/.ssh/postfix_ssh"
    "$HOME/.ssh/postfix_ssh.pem"  
    "$HOME/Downloads/postfix_ssh.pem"
    "./postfix_ssh"
    "./postfix_ssh.pem"
    "./terraform/postfix_ssh"
    "./terraform/postfix_ssh.pem"
)

FOUND_KEY=""

for location in "${SSH_LOCATIONS[@]}"; do
    if [ -f "$location" ]; then
        echo "✅ Found SSH key at: $location"
        FOUND_KEY="$location"
        break
    fi
done

if [ -z "$FOUND_KEY" ]; then
    echo "❌ SSH key not found in common locations."
    echo
    echo "📋 To deploy, you need the SSH key 'postfix_ssh':"
    echo "1. Download it from AWS Console → EC2 → Key Pairs"
    echo "2. Or find where you saved it when creating the instance"
    echo "3. Place it in one of these locations:"
    for location in "${SSH_LOCATIONS[@]}"; do
        echo "   - $location"
    done
    echo
    echo "4. Set correct permissions: chmod 600 /path/to/postfix_ssh"
    echo "5. Then run: ./deploy_existing_instance.sh"
else
    # Check permissions
    PERMS=$(stat -f "%A" "$FOUND_KEY" 2>/dev/null || stat -c "%a" "$FOUND_KEY" 2>/dev/null)
    if [ "$PERMS" != "600" ]; then
        echo "⚠️  Setting correct permissions (600) on SSH key..."
        chmod 600 "$FOUND_KEY"
    fi
    
    echo
    echo "🚀 Ready to deploy! Run:"
    echo "   ./deploy_existing_instance.sh"
    echo
    echo "💡 If the key path is different, edit deploy_existing_instance.sh line 6:"
    echo "   SSH_KEY_PATH=\"$FOUND_KEY\""
fi