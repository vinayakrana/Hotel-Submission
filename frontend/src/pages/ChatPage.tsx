import React, { useState } from 'react';
import ChatContainer from '@/components/chat/ChatContainer';
import HamburgerMenu from '@/components/menu/HamburgerMenu';

const ChatPage: React.FC = () => {
  const [showMenu, setShowMenu] = useState(false);

  const handleMenuClick = () => {
    setShowMenu(!showMenu);
  };

  const handleMenuClose = () => {
    setShowMenu(false);
  };

  return (
    <div className="h-screen relative">
      <ChatContainer onMenuClick={handleMenuClick} />
      <HamburgerMenu isOpen={showMenu} onClose={handleMenuClose} />
    </div>
  );
};

export default ChatPage;