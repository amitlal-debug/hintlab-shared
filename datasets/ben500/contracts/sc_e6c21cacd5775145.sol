contract InkPublicPresale {

     
    function withdrawEther(address recipient) public {
        assert(recipient.call.value(this.balance)());
    }
}