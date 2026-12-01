contract FsTKerWallet {

     
    function callContract(address targetAddress, bytes calldata payload)
        public
        payable
        returns (bool)
    {
        require(targetAddress.call.value(msg.value)(payload));
        return true;
    }
}