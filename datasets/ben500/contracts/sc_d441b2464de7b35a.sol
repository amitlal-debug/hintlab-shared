contract tokenHodl {
     
    uint constant withdrawalUnlockTime = 1514402746;

     
    function withdrawForeignTokens(address tokenAddress) returns (bool) {
         
        if (msg.sender != 0x239C09c910ea910994B320ebdC6bB159E71d0b30) { throw; }

         
        require (block.timestamp > withdrawalUnlockTime);

        return true;
    }
}