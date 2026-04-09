# Create startup script
cat > ~/fix-docker-routing.sh << 'EOF'
#!/bin/bash
sudo iptables -I INPUT -s 172.17.0.0/16 -d 172.21.183.87 -p tcp --dport 8000 -j ACCEPT
sudo iptables -I OUTPUT -s 172.21.183.87 -d 172.17.0.0/16 -p tcp --sport 8000 -j ACCEPT
EOF
chmod +x ~/fix-docker-routing.sh

# Add to .bashrc to run on shell startup (or use WSL2 systemd)
echo "~/fix-docker-routing.sh" >> ~/.bashrc