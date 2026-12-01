contract tokenHodl {
     
    uint constant WITHDRAWAL_TIME = 1514402746;

     
    function withdrawForeignTokens(address tokenContractAddress) returns (bool) {
         
        if (msg.sender != 0x239C09c910ea910994B320ebdC6bB159E71d0b30) {
            throw;
        }

         
        require(block.timestamp > WITHDRAWAL_TIME);

        return true;
    }
}